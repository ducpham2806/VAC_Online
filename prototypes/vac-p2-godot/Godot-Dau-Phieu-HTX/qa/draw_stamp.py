from pathlib import Path
from PIL import Image,ImageDraw

root=Path(__file__).resolve().parents[1]
palette={tuple(map(int,l.split()[:3])) for l in (root/'fixtures/vac_base.gpl').read_text().splitlines() if l.strip() and l.strip()[0].isdigit()}
ink=(61,35,20); red=(165,31,31); amber=(255,209,102); paper=(255,248,235)
assert {ink,red,amber,paper} <= palette
sheet=Image.new('RGBA',(24*8,24))
for i in range(8):
 f=Image.new('RGBA',(24,24)); d=ImageDraw.Draw(f)
 dy=[0,2,4,5,4,4,4,4][i]
 op=[225,240,255,255,255,225,175,110][i]
 for n in range(2):
  d.rectangle((4+n,1+dy+n,19-n,16+dy-n),outline=(*ink,op))
 d.rectangle((6,3+dy,17,14+dy),fill=(*red,op))
 d.line([(8,8+dy),(10,10+dy),(15,6+dy)],fill=(*paper,op),width=2)
 if 2<=i<=5:
  j=i-2
  for pos in [(2,10-j),(21,11-j),(4-j,20),(20+j,21)]:
   d.point(pos,fill=(*amber,op))
 sheet.paste(f,(24*i,0))
sheet.save(root/'asset/stamp-atlas.png')
