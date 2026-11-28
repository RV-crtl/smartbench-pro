import sys,json,csv,math
from pathlib import Path
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
sys.path.insert(0,'/tmp');from sbparse import *
P=Path('/mnt/data/SmartBench_RevD');D=json.load(open('/tmp/revd_geom.json'));b=parse((P/'smartbench-pro-rev-b.kicad_pcb').read_text());holes=[];cu=[];outline=Polygon([(2,0),(108,0),(110,2),(110,78),(108,80),(2,80),(0,78),(0,2)])
for p in D['pads']:
 if p['hole'] or p['type']=='thru_hole':
  f=next(f for f in kids(b,'footprint') if ref(f)==p['ref']);pd=min([p0 for p0 in kids(f,'pad') if unq(p0[1])==p['pin'] and p0[2]==p['type']],key=lambda p0:math.dist(tuple(map(float,get(p0,'at')[1:3])),(0,0))) if p['pin'] else None
  if pd is None:
   # Mounting and locating holes are represented by true copper/hole outline in geometry.
   g=unary_union([Polygon(x) for x in p['poly']]);holes.append((p['ref']+':NPTH',g,p['id']));continue
  dr=get(pd,'drill');d=float(dr[2] if dr[1]=='oval' else dr[1]);holes.append((p['ref']+':'+p['pin'],Point(p['x'],p['y']).buffer(d/2),p['id']))
 if not p['hole']:cu.append((p['ref']+':'+p['pin'],unary_union([Polygon(x) for x in p['poly']]),p['id']))
for i,v in enumerate(kids(b,'via')):
 x,y=map(float,get(v,'at')[1:3]);n=D['ids'][val(v,'net')];holes.append(('V'+str(i),Point(x,y).buffer(.15),n));cu.append(('V'+str(i),Point(x,y).buffer(.275),n))
for i,s in enumerate(kids(b,'segment')):
 g=LineString([tuple(map(float,get(s,k)[1:3])) for k in ['start','end']]).buffer(float(val(s,'width'))/2);cu.append(('S'+str(i),g,D['ids'][val(s,'net')]))
# via/through-hole pair distance independent of layer
ht=STRtree([x[1] for x in holes]);hd=[];mins=100
for i,(r,g,n) in enumerate(holes):
 for j in ht.query(g.buffer(1)):
  if j<=i:continue
  rr,gg,nn=holes[j];d=g.distance(gg);mins=min(mins,d)
  if d<.3-1e-6:hd.append((r,rr,d))
edge=[(r,g.distance(outline.boundary)) for r,g,n in cu if not outline.contains(g) or g.distance(outline.boundary)<.5-1e-6]
report=json.load(open(P/'validation/routing_audit.json'));report.update(drill_pair_clearance_under_0_3mm=len(hd),minimum_checked_drill_pair_clearance_mm=round(mins,4),copper_edge_clearance_under_0_5mm=len(edge));(P/'validation/routing_audit.json').write_text(json.dumps(report,indent=2));
for name,rows,h in [('drill_clearance.csv',hd,['hole_a','hole_b','gap_mm']),('edge_clearance.csv',edge,['feature','gap_mm'])]:
 with open(P/'validation'/name,'w') as f:w=csv.writer(f);w.writerow(h);w.writerows(rows)
print(report);print('drill',hd[:10],'edge',edge[:10])
# Project constraints explicitly align with actual selected process, not a waiver of actual violations.
p=P/'smartbench-pro-rev-b.kicad_pro';j=json.load(open(p));r=j['board']['design_settings']['rules'];r.update(min_clearance=.15,min_track_width=.15,min_via_diameter=.55,min_via_annular_width=.125,min_hole_to_hole=.3,min_through_hole_diameter=.3,min_text_height=.75,min_text_thickness=.12);# Hole to copper remains 0.3 as original; native DRC must verify.
for c in j['net_settings']['classes']:c['clearance']=.15;c['via_diameter']=.55;c['via_drill']=.3;c['track_width']=.8 if c['name']=='PWR' else .2
p.write_text(json.dumps(j,indent=2)+'\n');(P/'smartbench-pro-rev-b.kicad_dru').write_text('''(version 1)\n# Rev D: 0.15 mm minimum trace/spacing, 0.55/0.30 mm through vias.\n# Power paths use widened traces where geometry permits; review every neck-down.\n(rule "Power routing preference"\n (constraint track_width (min 0.15mm) (opt 0.8mm))\n (condition "A.NetClass == 'PWR'"))\n''')
# Set root labels to new revision without changing hierarchy UUIDs.
p=P/'smartbench-pro-rev-b.kicad_sch';a=parse(p.read_text());tb=get(a,'title_block');get(tb,'rev')[1]=q('D');get(tb,'title')[1]=q('SmartBench Pro | Routed engineering candidate');
for t in kids(a,'text'):
 if 'CANDIDATE' in unq(t[1]):t[1]=q('REV D • 5 V / 350 mA • 4 layers • native ERC/DRC pending')
p.write_text(dump(a)+'\n')
