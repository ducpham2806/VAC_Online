from pathlib import Path
from PIL import Image,ImageDraw
root=Path(__file__).resolve().parents[1]
pal={tuple(map(int,l.split()[:3])) for l in (root/'fixtures/vac_base.gpl').read_text().splitlines() if l.strip() and l.strip()[0].isdigit()}
ink=(61,35,20); wood=(200,138,75); gold=(255,209,102); cream=(255,248,235)
assert {ink,wood,gold,cream}<=pal
atlas=Image.new('RGBA',(160,22))
for i in range(8):
 frame=Image.new('RGBA',(20,22)); pen=ImageDraw.Draw(frame)
 pen.polygon([(4,3),(15,3),(15,6),(11,10),(11,12),(15,16),(15,19),(4,19),(4,16),(8,12),(8,10),(4,6)],fill=(*cream,255),outline=(*ink,255))
 pen.rectangle((3,2,16,4),fill=(*wood,255),outline=(*ink,255))
 pen.rectangle((3,17,16,19),fill=(*wood,255),outline=(*ink,255))
 pen.line((6+min(2,i//3),6,13-min(2,i//3),6),fill=(*gold,255))
 if i<5: pen.line((7+int(i>2),7,12-int(i>2),7),fill=(*gold,255))
 if i>1: pen.line((7-max(0,i//3-1),15,12+max(0,i//3-1),15),fill=(*gold,255))
 if i>4: pen.line((8,14,11,14),fill=(*gold,255))
 pen.point((9+(i%2),9+i%5),fill=(*wood,255))
 atlas.paste(frame,(20*i,0))
atlas.save(root/'asset/hourglass.png')
