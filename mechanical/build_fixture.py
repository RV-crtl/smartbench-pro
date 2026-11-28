"""Generate a nonconductive open bench base from the actual PCB hole centres.
Not a closed enclosure or a heat/safety certification. No CAD placement changes.
"""
from pathlib import Path
import sys,json,math
import cadquery as cq
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from sbparse import parse,kids,ref,get
board=parse((ROOT/'smartbench-pro-rev-b.kicad_pcb').read_text())
centres={ref(f):tuple(map(float,get(f,'at')[1:3])) for f in kids(board,'footprint') if ref(f) in {'H1','H2','H3','H4'}}
assert len(centres)==4
# CAD's Y points down; fixture uses X right / Y up relative to board centre.
pts=[(x-45,32-y) for x,y in centres.values()]
width,height=94,68
floor=4.0; post_height=7.; post_d=5.6; bore=3.4; recess=6.8; recess_depth=2.6
base=cq.Workplane('XY').rect(width,height).extrude(floor).edges('|Z').fillet(4.5)
posts=cq.Workplane('XY',origin=(0,0,floor)).pushPoints(pts).circle(post_d/2).extrude(post_height)
base=base.union(posts)
for x,y in pts:
 base=base.cut(cq.Workplane('XY').center(x,y).circle(bore/2).extrude(floor+post_height+1))
 base=base.cut(cq.Workplane('XY').center(x,y).circle(recess/2).extrude(recess_depth))
assert base.val().isValid()
assert len(base.solids().vals())==1
out=ROOT/'mechanical';cq.exporters.export(base,str(out/'smartbench_open_base.step'));cq.exporters.export(base,str(out/'smartbench_open_base.stl'),tolerance=.05,angularTolerance=.1)
D=json.load(open(ROOT/'validation/geometry_input.json'))
conflicts=[]
for name,(x,y) in centres.items():
 support=Point(x,y).buffer(post_d/2)
 for p in D['pads']:
  if p['ref']==name or not p['mask']&8:continue
  if support.intersects(unary_union([Polygon(z) for z in p['poly']])):conflicts.append([name,p['ref'],p['pin']])
# Check bottom explicit copper and via pads as a mechanical caution. Tented copper still exists under mask.
from shapely.geometry import LineString
from sbparse import val
near=[]
for name,(x,y) in centres.items():
 support=Point(x,y).buffer(post_d/2)
 for s in kids(board,'segment'):
  if val(s,'layer')!='B.Cu':continue
  a,b=[tuple(map(float,get(s,k)[1:3])) for k in ('start','end')]
  if support.intersects(LineString([a,b]).buffer(float(val(s,'width'))/2)):near.append([name,'track',val(s,'net')])
 for v in kids(board,'via'):
  p=Point(*map(float,get(v,'at')[1:3])).buffer(float(val(v,'size'))/2)
  if support.intersects(p):near.append([name,'via',val(v,'net')])
bb=base.val().BoundingBox()
report={'fixture':'open nonconductive support; no enclosure/thermal rating','board_mount_centres_mm':centres,'fixture_hole_centres_mm':pts,'fixture_dimensions_mm':[bb.xlen,bb.ylen,bb.zlen],'standoff_mm':post_height,'bore_mm':bore,'base_solid_valid':base.val().isValid(),'base_volume_mm3':round(base.val().Volume(),2),'bottom_pad_overlap':conflicts,'bottom_track_or_via_overlap':near,'qualification':'physical fit, fastener choice, insulation, actual filled-zone and hot-resistor temperature inspection pending'}
(out/'mechanical_check.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
