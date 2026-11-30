from pathlib import Path
from PIL import Image,ImageDraw
p=Path(__file__).resolve().parents[1]
pal={tuple(map(int,l.split()[:3])) for l in (p/'fixtures/vac_base.gpl').read_text().splitlines() if l.strip() and l.strip()[0].isdigit()}
earth=(61,35,20); cream=(255,248,235); amber=(255,209,102)
assert {earth,cream,amber}<=pal
atlas=Image.new('RGBA',(192,24))
for i in range(8):
 im=Image.new('RGBA',(24,24)); d=ImageDraw.Draw(im)
 h=[15,14,12,9,7,5,4,3][i]; alpha=[180,235,255,255,255,200,130,80][i]
 d.rectangle((9,h-3,13,h+3),fill=(*earth,alpha))
 d.rectangle((7,h-1,15,h+1),fill=(*earth,alpha))
 d.rectangle((10,h-2,12,h+2),fill=(*cream,alpha))
 d.rectangle((8,h,14,h),fill=(*cream,alpha))
 if 1<=i<=5:
  for x,y in [(3+i//2,h+3),(19-i//3,h+5),(16,h-3)]:d.point((x,y),fill=(*amber,alpha))
 atlas.paste(im,(24*i,0))
atlas.save(p/'asset/stamina-rise.png')
