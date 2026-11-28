import sys,json,math,csv,uuid,collections,shutil,subprocess
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
from shapely.strtree import STRtree
sys.path.insert(0,'/tmp');from sbparse import *
D=json.load(open('/tmp/revd_geom.json'));P=Path('/mnt/data/SmartBench_RevD');W=int(D['W']*10)+1;H=int(D['H']*10)+1;M=W*H;names={v:k for k,v in D['ids'].items()};b=parse((P/'smartbench-pro-rev-b.kicad_pcb').read_text());b=[x for x in b if not(isinstance(x,list) and x[0] in ['segment','via','zone'])];layers=['F.Cu','In1.Cu','In2.Cu','B.Cu'];segments=set();vias=set();unit=.1

def xyz(k):return (k%W,k%M//W,k//M)
def uid():return q(str(uuid.uuid4()))
for f in ['/tmp/fanbest.txt','/tmp/routes-fanbest.txt','/tmp/repairroutes.txt']:
 for line in open(f):
  n,count,*v=map(int,line.split());assert count==len(v);pts=[xyz(i) for i in v];last=pts[0];prev=last;old=None
  def seg(a,c):
   if a!=c:segments.add((n,a[2],*sorted([a[:2],c[:2]])))
  for p in pts[1:]:
   if p[2]!=prev[2]:
    seg(last,prev);assert p[:2]==prev[:2];vias.add((n,*p[:2]));last=p;old=None
   else:
    dr=(p[0]-prev[0],p[1]-prev[1]);
    if old is not None and dr!=old:seg(last,prev);last=prev
    old=dr
   prev=p
  seg(last,prev)
# Validate physical copper independently; track paths are real board geometry, not just routes on a graph.
features=[]
for p in D['pads']:
 g=unary_union([Polygon(v) for v in p['poly']]);features.append(dict(net=p['id'],label=p['ref']+':'+p['pin'],kind='hole' if p['hole'] else 'pad',mask=p['mask'],g=g,center=(p['x'],p['y'])))
for n,l,a,c in sorted(segments):features.append(dict(net=n,label=f'S{len(features)}',kind='track',mask=1<<l,g=LineString([(a[0]/10,a[1]/10),(c[0]/10,c[1]/10)]).buffer(.075,quad_segs=12),a=a,c=c,l=l,width=.15))
for n,x,y in sorted(vias):features.append(dict(net=n,label=f'V{len(features)}',kind='via',mask=15,g=Point(x/10,y/10).buffer(.275,quad_segs=16),center=(x/10,y/10)))
# widen power tracks where actual clearances support it. Avoid blanket skinny 0.15mm power routing.
power={'DUT_SUPPLY_5V','VIN_PROT','SW_OUT','MON_OUT','DUT_OUT','REF_BUS','LOAD_A_DRAIN','LOAD_B_DRAIN','3V3','3V3_A'};g=[f['g'] for f in features];tree=STRtree(g);widened=0
for i,f in enumerate(features):
 if f['kind']!='track' or names.get(f['net']) not in power:continue
 a,c=f['a'],f['c'];ln=LineString([(a[0]/10,a[1]/10),(c[0]/10,c[1]/10)])
 for width in ([.8,.6,.4,.3,.2] if names[f['net']] not in ['3V3','3V3_A'] else [.4,.3,.2]):
  cand=ln.buffer(width/2,quad_segs=12);near=tree.query(cand.buffer(.17));
  if all(not(f['mask']&features[j]['mask']) or f['net']==features[j]['net'] or cand.distance(features[j]['g'])>=.15-1e-6 for j in near if j!=i):
   # previous widened features could exceed original tree envelope; separately inspect those.
   if all(not(f['mask']&h['mask']) or f['net']==h['net'] or cand.distance(h['g'])>=.15-1e-6 for h in features[:i] if h['kind']=='track' and h['width']>.15):
    f['g']=cand;f['width']=width;widened+=1;break
# direct shape intersections and connectivity by union-find per layer and plated transitions
geoms=[f['g'] for f in features];tree=STRtree(geoms);parent=list(range(len(features)))
def find(i):
 while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
 return i
def join(i,j):parent[find(i)]=find(j)
viol=[];shorts=[];minclr=1e9;holeviol=[]
for i,f in enumerate(features):
 for j in tree.query(f['g'].buffer(.2)):
  if j<=i:continue
  h=features[j];
  if not f['mask']&h['mask']:continue
  d=f['g'].distance(h['g']);
  if f['net']==h['net'] and f['net']>0:
   if d<1e-6:join(i,j)
   if f['kind']==h['kind']=='via' and math.dist(f['center'],h['center'])<.55-1e-6:holeviol.append((f['label'],h['label'],math.dist(f['center'],h['center'])))
   continue
  if f['net']<=0 and h['net']<=0:continue
  minclr=min(minclr,d)
  if d<1e-6:shorts.append((f['label'],h['label'],names.get(f['net'],'NC'),names.get(h['net'],'NC'),d))
  elif d<.15-1e-5:viol.append((f['label'],h['label'],names.get(f['net'],'NC'),names.get(h['net'],'NC'),round(d,5)))
by=collections.defaultdict(lambda:collections.defaultdict(list))
for i,f in enumerate(features):
 if f['kind']=='pad' and f['net']>0:by[f['net']][find(i)].append(f['label'])
opens={names[n]:list(groups.values()) for n,groups in by.items() if len(groups)>1};print('segments',len(segments),'vias',len(vias),'widened',widened,'open nets',opens,'shorts',len(shorts),'clearance',len(viol),'via same-net overlap',len(holeviol),'min',minclr,flush=True)
# export native-format copper, note zone intentionally unfilled until KiCad
for f in features:
 if f['kind']=='track':
  a,c=f['a'],f['c'];b.append(['segment',['start',str(a[0]/10),str(a[1]/10)],['end',str(c[0]/10),str(c[1]/10)],['width',str(f['width'])],['layer',q(layers[f['l']])],['net',q(names[f['net']])],['uuid',uid()]])
 elif f['kind']=='via':
  x,y=f['center'];b.append(['via',['at',str(x),str(y)],['size','.55'],['drill','.3'],['layers',q('F.Cu'),q('B.Cu')],['net',q(names[f['net']])],['uuid',uid()]])
# ground zone no filled polygon until KiCad refill
b.append(['zone',['net',q('GND')],['layer',q('In1.Cu')],['uuid',uid()],['hatch','edge','.5'],['connect_pads',['clearance','.2']],['min_thickness','.2'],['fill','yes',['thermal_gap','.25'],['thermal_bridge_width','.3']],['polygon',['pts',*[['xy',str(x),str(y)] for x,y in [(2.3,.6),(107.7,.6),(109.4,2.3),(109.4,77.7),(107.7,79.4),(2.3,79.4),(.6,77.7),(.6,2.3)]]]]])
(P/'smartbench-pro-rev-b.kicad_pcb').write_text(dump(b)+'\n')
V=P/'validation';
for name,rows,head in [('copper_clearance.csv',viol,['feature_a','feature_b','net_a','net_b','distance_mm']),('copper_shorts.csv',shorts,['feature_a','feature_b','net_a','net_b','distance_mm']),('via_spacing.csv',holeviol,['via_a','via_b','center_spacing_mm'])]:
 with open(V/name,'w') as fi:w=csv.writer(fi);w.writerow(head);w.writerows(rows)
(V/'copper_open_nets.json').write_text(json.dumps(opens,indent=2));report={'board_mm':[D['W'],D['H']],'tracks':len(segments),'vias':len(vias),'widened_tracks':widened,'length_mm':round(sum(math.dist(a,c)/10 for n,l,a,c in segments),2),'open_nets':opens,'cross_net_contacts':len(shorts),'clearances_below_0.15mm':len(viol),'same_net_via_spacing_findings':len(holeviol),'ground_zone':'unfilled, native refill required','native_erc_drc':'not available'};(V/'routing_audit.json').write_text(json.dumps(report,indent=2))
# Actual geometry render, not imagined board
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as Patch,Rectangle
fig,axs=plt.subplots(2,2,figsize=(16,11.5),facecolor='#f3f5f6');colors=['#e9b44d','#69bdb8','#9c79cf','#c06b5d']
for l,ax in enumerate(axs.flat):
 ax.set_facecolor('#163833');ax.set_xlim(-1,111);ax.set_ylim(81,-1);ax.set_aspect('equal');ax.set_title(f'{layers[l]} · actual copper geometry',fontsize=13,weight='bold');ax.set_xticks([]);ax.set_yticks([])
 for f in features:
  if not f['mask']>>l&1:continue
  g=f['g'];co=colors[l] if f['kind']=='track' else '#e2c47b' if f['kind'] in ('pad','via') else '#122020';
  for poly in ([g] if g.geom_type=='Polygon' else list(g.geoms)):
   ax.add_patch(Patch(np.array(poly.exterior.coords),facecolor=co,edgecolor='none',alpha=.93))
 for r,(x,y,a) in D['poses'].items():
  if l==0 and (r.startswith(('U','J','Q','D','TP')) or r in ('R39','R40','R41','F1')):ax.text(x,y,r,color='white',fontsize=4.8,ha='center',va='center')
fig.suptitle('SMARTBENCH PRO  /  REV D   •   ROUTING CANDIDATE',fontsize=20,weight='bold',color='#152b2c');fig.text(.5,.025,f'{len(segments):,} track segments  |  {len(vias)} vias  |  {len(opens)} open nets  |  ground zone not filled  |  NOT fabrication approved',ha='center',fontsize=11);fig.tight_layout(rect=[0,.04,1,.94]);fig.savefig(P/'copper-preview.png',dpi=180);plt.close(fig)
