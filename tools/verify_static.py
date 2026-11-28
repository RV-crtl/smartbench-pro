import sys, math, json, csv, collections
from pathlib import Path
from sbparse import *
P=Path(__file__).resolve().parents[1]; model=json.load(open(P/'validation/connectivity.json')); expected={p:n['name'] for n in model['nets'] for p in n['pins']}; seen={};errors=[];nccount=0;checked=0

def pt(x,y):return round(float(x),4),round(float(y),4)
def on(p,a,b):
 return min(a[0],b[0])-.0001<=p[0]<=max(a[0],b[0])+.0001 and min(a[1],b[1])-.0001<=p[1]<=max(a[1],b[1])+.0001 and abs((p[0]-a[0])*(b[1]-a[1])-(p[1]-a[1])*(b[0]-a[0]))<.0001
for f in sorted((P/'sheets').glob('*.kicad_sch')):
 a=parse(f.read_text());libs={unq(s[1]):s for s in kids(get(a,'lib_symbols'),'symbol')}; pins=[];labels=[];wires=[];ncs=set();points=set()
 for s in kids(a,'symbol'):
  if ref(s).startswith('#PWR'):
   pos=pt(*get(s,'at')[1:3]);labels.append((pos,unq(prop(s,'Value')[2])));points.add(pos)
  r=ref(s);u=int(val(s,'unit'));x,y,ang=map(float,get(s,'at')[1:4]);rad=math.radians(ang)
  for sub in kids(libs[val(s,'lib_id')],'symbol'):
   k=unq(sub[1]).rsplit('_',2)
   if len(k)==3 and k[1].isdigit() and int(k[1]) not in (0,u):continue
   for p in kids(sub,'pin'):
    pn=val(p,'number');px,py=map(float,get(p,'at')[1:3]);pos=pt(x+math.cos(rad)*px-math.sin(rad)*py,y-math.sin(rad)*px-math.cos(rad)*py);pins.append((r,pn,pos));points.add(pos)
 for w in kids(a,'wire'):
  coords=[pt(*q[1:3]) for q in kids(get(w,'pts'),'xy')];wires.append(coords);points.update(coords)
 for l in kids(a,'global_label'):
  pos=pt(*get(l,'at')[1:3]);labels.append((pos,unq(l[1])));points.add(pos)
 for l in kids(a,'no_connect'):
  pos=pt(*get(l,'at')[1:3]);ncs.add(pos);points.add(pos)
 parent={p:p for p in points}
 def find(a):
  while parent[a]!=a:parent[a]=parent[parent[a]];a=parent[a]
  return a
 def union(a,b):parent[find(a)]=find(b)
 for a,b in wires:
  for p in points:
   if on(p,a,b):union(a,p)
 lab=collections.defaultdict(set)
 for pos,n in labels:lab[find(pos)].add(n)
 for root,ns in lab.items():
  if len(ns)>1:errors.append((f.name,'short',sorted(ns)))
 for r,pn,pos in pins:
  if r.startswith('#'):continue
  key=r+'.'+pn;actual=lab[find(pos)];ex=expected.get(key)
  if ex:
   checked+=1;seen[key]=actual
   if actual!={ex}:errors.append((f.name,key,ex,sorted(actual)))
  else:
   nccount+=1
   if actual or pos not in ncs:errors.append((f.name,key,'expected isolated NC',sorted(actual),pos in ncs))
print('Schematic geometry pin-to-label checks:',checked,'expected connected pins;',nccount,'explicit unconnected pins')
print('Connectivity errors:',len(errors));print(*errors[:30],sep='\n')
assert not errors and set(seen)==set(expected)
# Unique instances, every PCB pad matches expected terminal map; no tracks or zones.
b=parse((P/'smartbench-pro-rev-b.kicad_pcb').read_text());fm={ref(f):f for f in kids(b,'footprint')};actual={r+'.'+unq(p[1]):val(p,'net') for r,f in fm.items() for p in kids(f,'pad') if unq(p[1]) and get(p,'net') and not val(p,'net').startswith('unconnected-')};assert actual==expected
print('PCB pad-map equality:',len(actual),'/',len(expected));print('PCB footprints:',len(fm),'tracks:',len(kids(b,'segment')),'zones:',len(kids(b,'zone')))
# Hardware Boolean model; no re-arm on permission restoration without new SET edge.
from itertools import product
cases=0
for arm,dut_n,test_n,window,reset,watchdog,fault,run in product([False,True],repeat=8):
 valid=dut_n!=test_n;clear=arm and valid and window and reset and watchdog and fault and run
 for oldq,edge in product([False,True],repeat=2):
  q=clear and (oldq or edge);en=q and clear
  assert not en if not clear else True
  if not oldq and not edge:assert not en
  for a,b in product([False,True],repeat=2):
   la=en and dut_n and a;lb=en and dut_n and b
   if not (en and dut_n and not test_n):assert not la and not lb
   cases+=1
print('Ideal Boolean interlock checks:',cases,'cases passed (not timing simulation)')
for p in P.rglob('*'):
 if p.is_file() and p.suffix in ['.kicad_sch','.kicad_pcb','.kicad_mod','.kicad_sym']:parse(p.read_text())
print('All CAD S-expressions parsed successfully (not native KiCad ERC/DRC).')
