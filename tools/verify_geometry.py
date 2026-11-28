from pathlib import Path
import sys,math,json,collections,heapq,uuid,csv
import numpy as np
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union
from shapely import intersects_xy
from shapely.strtree import STRtree
P=Path(__file__).resolve().parents[1];sys.path.insert(0,str(P/'tools'));from sbparse import *
B=P/'smartbench-pro-rev-b.kicad_pcb';b=parse(B.read_text());D=json.load(open(P/'validation/geometry_input.json'));L=['F.Cu','In1.Cu','In2.Cu','B.Cu'];fm={ref(f):f for f in kids(b,'footprint')};uid=lambda:q(str(uuid.uuid4()));outline=Polygon(D['outline']);safe=outline.buffer(-.5);features=[]
for p in D['pads']:
 g=unary_union([Polygon(po) for po in p['poly']]);n=p['net'];pd=next((k for k in kids(fm[p['ref']],'pad') if unq(k[1])==p['pin'] and k[2]==p['type']),None);dr=get(pd,'drill') if pd else None;h=Point(p['x'],p['y']).buffer(float(dr[2] if dr[1]=='oval' else dr[1])/2,quad_segs=32) if dr else None
 if p['hole']:h=g
 features.append(dict(kind='hole' if p['hole'] else 'pad',net=n,mask=p['mask'],g=g,h=h,label=p['ref']+':'+p['pin'],center=(p['x'],p['y'])))
for i,s in enumerate(kids(b,'segment')):
 a,c=[tuple(map(float,get(s,k)[1:3])) for k in ('start','end')];w=float(val(s,'width'));l=L.index(val(s,'layer'));features.append(dict(kind='track',net=val(s,'net'),mask=1<<l,g=LineString([a,c]).buffer(w/2,quad_segs=16),h=None,label=f'track:{i}',a=a,c=c,w=w,l=l))
for i,v in enumerate(kids(b,'via')):
 x,y=map(float,get(v,'at')[1:3]);size=float(val(v,'size'));dr=float(val(v,'drill'));features.append(dict(kind='via',net=val(v,'net'),mask=15,g=Point(x,y).buffer(size/2,quad_segs=24),h=Point(x,y).buffer(dr/2,quad_segs=24),label=f'via:{i}',center=(x,y)))

pt=lambda p:tuple(round(float(v),6) for v in p[1:3])
def arcpts(a):
 s,m,e=[pt(get(a,k)) for k in ('start','mid','end')];x1,y1=s;x2,y2=m;x3,y3=e;den=2*(x1*(y2-y3)+x2*(y3-y1)+x3*(y1-y2))
 if abs(den)<1e-10:return [s,m,e]
 cx=((x1*x1+y1*y1)*(y2-y3)+(x2*x2+y2*y2)*(y3-y1)+(x3*x3+y3*y3)*(y1-y2))/den;cy=((x1*x1+y1*y1)*(x3-x2)+(x2*x2+y2*y2)*(x1-x3)+(x3*x3+y3*y3)*(x2-x1))/den;an=[math.atan2(y-cy,x-cx) for x,y in (s,m,e)];span=(an[2]-an[0])%(2*math.pi)
 if (an[1]-an[0])%(2*math.pi)>span:span-=2*math.pi
 r=math.dist(s,(cx,cy));return [(cx+r*math.cos(an[0]+span*i/48),cy+r*math.sin(an[0]+span*i/48)) for i in range(49)]
kos=[]
for z in kids(fm['U1'],'zone') + [z for z in kids(b,'zone') if get(z,'keepout')]:
 po=[]
 for a in get(get(z,'polygon'),'pts')[1:]:
  if a[0]=='xy':po.append(pt(a))
  elif a[0]=='arc':po+=arcpts(a)
 if len(po)<3:continue
 mask=sum(1<<L.index(unq(l)) for l in (get(z,'layers') or get(z,'layer'))[1:] if unq(l) in L);g=Polygon(po).buffer(0)
 if val(get(z,'keepout'),'tracks')=='not_allowed':kos.append((val(z,'name'),mask,g))
# Geometric audit with actual copper geometry, all vias on all layers. Unfilled zones deliberately excluded.
tree=STRtree([f['g'] for f in features]);par=list(range(len(features)))
def find(i):
 while par[i]!=i:par[i]=par[par[i]];i=par[i]
 return i
def join(i,j):par[find(i)]=find(j)
shorts=[];clear=[];holeclr=[];drill=[];edge=[];ko=[];minimum=1e9;minhc=1e9
for i,f in enumerate(features):
 g=f['g'];h=f.get('h');name=f.get('label',str(i))
 if not safe.covers(g):edge.append((name,f['net'],round(g.distance(outline.boundary),4)))
 if f['kind'] in ('track','via'):
  for nm,m,k in kos:
   if f['mask']&m and g.intersects(k):ko.append((name,f['net'],nm))
 for j in tree.query(g.buffer(.36)):
  if j<=i:continue
  z=features[j];gg=z['g'];hh=z.get('h');nn=z.get('label',str(j));d=g.distance(gg)
  if h is not None and hh is not None and h.distance(hh)<.3-1e-6:drill.append((name,nn,round(h.distance(hh),5)))
  if f['net']!=z['net'] or not f['net']:
   for h0,g0,hname,gname,hhkind,is_hole in [(h,gg,name,nn,f['kind'],z['kind']=='hole'),(hh,g,nn,name,z['kind'],f['kind']=='hole')]:
    if h0 is not None and not is_hole:
     v=h0.distance(g0);minhc=min(minhc,v)
     if v<(.25 if hhkind=='via' else .3)-1e-6:holeclr.append((hname,gname,hhkind,round(v,5)))
  if not f['mask']&z['mask']:continue
  if f['net'] and f['net']==z['net']:
   if d<1e-6:join(i,j)
  elif f['net'] or z['net']:
   minimum=min(minimum,d)
   if d<1e-6:shorts.append((name,nn,f['net'],z['net']))
   elif d<.15-1e-5:clear.append((name,nn,f['net'],z['net'],round(d,5)))
by=collections.defaultdict(lambda:collections.defaultdict(list))
for i,f in enumerate(features):
 if f['kind']=='pad' and f['net']:by[f['net']][find(i)].append(f['label'])
opens={n:list(v.values()) for n,v in by.items() if len(v)>1};print('audit',len(opens),len(shorts),len(clear),len(drill),len(edge),len(ko),len(holeclr),flush=True)

report=json.load(open(P/'validation/routing_audit.json'))
report.update(dict(audit_performed_on_final_pcb=True,open_nets=opens,cross_net_contacts=len(shorts),**{'clearances_below_0.15mm':len(clear),'drill_pair_clearance_under_0.3mm':len(drill),'copper_edge_clearance_under_0.5mm':len(edge)},hole_to_foreign_copper_below_rule=len(holeclr),minimum_checked_hole_to_foreign_copper_mm=round(minhc,6),minimum_checked_clearance_mm=round(minimum,6),keepout_findings=len(ko),tracks=len(kids(b,'segment')),vias=len(kids(b,'via')),zones=len(kids(b,'zone')),connected_pad_nets=len(by)-len(opens)))
report['geometry_scope']='Explicit routed copper using placement-derived pad polygons, conservative chamfered outline, circular drill approximations; unfilled zones and native rules excluded.'
report['native_erc_drc']='not executed'
(P/'validation/routing_audit.json').write_text(json.dumps(report,indent=2)+'\n')
for name,rows in [('final_shorts',shorts),('final_clearance',clear),('final_hole_clearance',holeclr),('final_drill',drill),('final_edge',edge),('final_keepout',ko)]:
 with open(P/'validation'/f'{name}.csv','w') as out:csv.writer(out).writerows(rows)
print('Final',len(by),report['tracks'],report['vias'],report['zones'],minimum,minhc)
if any([opens,shorts,clear,holeclr,drill,edge,ko]):sys.exit(1)
