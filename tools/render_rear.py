"""A restrained back-silkscreen preview derived from the board file, not a KiCad render."""
import sys,json,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
sys.path.insert(0,str(Path(__file__).resolve().parent));from sbparse import *
P=Path(__file__).resolve().parents[1];b=parse((P/'smartbench-pro-rev-b.kicad_pcb').read_text());D=json.load(open(P/'validation/geometry_input.json'));S=16;M=40
im=Image.new('RGB',(90*S+2*M,64*S+2*M),'#dadddf');dr=ImageDraw.Draw(im)
def xy(x,y):return (M+(90-x)*S,M+y*S)
dr.rounded_rectangle((M,M,M+90*S,M+64*S),radius=4*S,fill='#20282b',outline='#b7a574',width=2)
rear=[]
for p in D['pads']:
 if not p['mask']&8 and not p['hole']:continue
 if p['type'] not in ('thru_hole','np_thru_hole'):continue
 for poly in p['poly']:
  dr.polygon([xy(*z) for z in poly],fill='#bfaa72' if not p['hole'] else '#dadddf')
  rear.append((p['ref']+':'+p['pin'],Polygon(poly)))
 if not p['hole']:
  cx,cy=xy(p['x'],p['y']);dr.ellipse((cx-S*.4,cy-S*.4,cx+S*.4,cy+S*.4),fill='#24282a')
fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';boldpath='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
issues=[]
for a in kids(b,'gr_text'):
 if val(a,'layer')!='B.SilkS':continue
 text=unq(a[1]);x,y=map(float,get(a,'at')[1:3]);size=float(get(get(get(a,'effects'),'font'),'size')[1]);f=ImageFont.truetype(boldpath if text=='SMARTBENCH PRO' else fontpath,max(10,round(size*S*1.18)))
 cx,cy=xy(x,y);dr.text((cx,cy),text,font=f,anchor='mm',fill='#f3f5f2');# conservative approximate KiCad letter extents (not native silk DRC)
 ww=max(len(text)*size*.75,f.getlength(text)/S);g=box(x-ww/2,y-size*.8,x+ww/2,y+size*.8)
 for label,poly in rear:
  if g.intersects(poly.buffer(.15)):issues.append([text,label])
for a in kids(b,'gr_line'):
 if val(a,'layer')!='B.SilkS':continue
 dr.line([xy(*map(float,get(a,k)[1:3])) for k in ('start','end')],fill='#e1e5e3',width=max(1,round(float(get(get(a,'stroke'),'width')[1])*S)))
im.save(P/'rear-preview.png');(P/'validation/revg_rear_review.json').write_text(json.dumps({'approximate_text_to_through_hole_conflicts':issues,'scope':'mirrored back silk preview, conservative text bounding boxes vs through-hole pads only; native DRC required'},indent=2)+'\n');print('rear estimated text conflicts',issues)
