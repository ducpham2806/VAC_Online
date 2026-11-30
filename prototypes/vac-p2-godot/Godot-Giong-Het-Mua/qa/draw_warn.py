from pathlib import Path
from PIL import Image,ImageDraw
p=Path(__file__).resolve().parents[1]
pal={tuple(map(int,l.split()[:3])) for l in (p/'fixtures/vac_base.gpl').read_text().splitlines() if l.strip() and l.strip()[0].isdigit()}
ink=(61,35,20); paper=(255,248,235); gold=(255,209,102); brown=(168,107,0)
assert {ink,paper,gold,brown}<=pal
sheet=Image.new('RGBA',(192,24))
for i in range(8):
 f=Image.new('RGBA',(24,24)); d=ImageDraw.Draw(f)
 y=[4,3,2,2,2,2,2,2][i]
 op=[165,210,255,255,255,215,150,90][i]
 d.rounded_rectangle((5,y,18,y+16),radius=4,fill=(*gold,op),outline=(*ink,op),width=2)
 d.line((11,y+4,11,y+9),fill=(*ink,op),width=2)
 d.point((11,y+12),fill=(*ink,op))
 if 2<=i<=5:
  d.point((2,y+5+i%2),fill=(*gold,op))
  d.point((21,y+12-i%2),fill=(*brown,op))
 sheet.paste(f,(i*24,0))
sheet.save(p/'asset/seed-warning.png')
