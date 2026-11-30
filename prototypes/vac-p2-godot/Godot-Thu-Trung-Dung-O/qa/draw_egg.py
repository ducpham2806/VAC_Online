from pathlib import Path
from PIL import Image,ImageDraw
p=Path(__file__).resolve().parents[1]
pal={tuple(map(int,l.split()[:3])) for l in (p/'fixtures/vac_base.gpl').read_text().splitlines() if l.strip() and l.strip()[0].isdigit()}
ink=(61,35,20); ivory=(255,248,235); ochre=(224,199,154); gold=(255,209,102)
assert {ink,ivory,ochre,gold}<=pal
sheet=Image.new('RGBA',(192,24))
shape=( (11,0),(14,1),(16,4),(17,7),(16,10),(14,12),(10,12),(7,10),(6,7),(7,4),(9,1) )
for i in range(8):
 f=Image.new('RGBA',(24,24)); d=ImageDraw.Draw(f)
 off=[10,8,6,4,3,2,2,2][i]
 op=[180,230,255,255,255,215,140,90][i]
 d.polygon([(x,y+off) for x,y in shape],fill=(*ivory,op),outline=(*ink,op))
 d.line((14,9+off,11,10+off),fill=(*ochre,op),width=2)
 if 1<=i<=5:
  d.point((3+i//2,10+off),fill=(*gold,op))
  d.point((21-i//2,6+off),fill=(*gold,op))
 sheet.paste(f,(i*24,0))
sheet.save(p/'asset/egg-pickup.png')
