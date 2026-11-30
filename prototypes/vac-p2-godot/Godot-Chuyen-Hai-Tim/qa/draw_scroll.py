from pathlib import Path
from PIL import Image,ImageDraw
p=Path(__file__).resolve().parents[1]
palette={tuple(map(int,line.split()[:3])) for line in (p/'fixtures/vac_base.gpl').read_text().splitlines() if line.strip() and line.strip()[0].isdigit()}
ink=(61,35,20); paper=(255,248,235); wood=(200,138,75); gold=(255,209,102); brown=(110,65,33)
assert {ink,paper,wood,gold,brown} <= palette
atlas=Image.new('RGBA',(192,24))
for i in range(8):
    im=Image.new('RGBA',(24,24)); pen=ImageDraw.Draw(im)
    top=[7,6,5,4,4,4,4,4][i]
    bottom=[14,15,17,19,19,19,19,19][i]
    alpha=[175,220,255,255,255,220,150,90][i]
    pen.rectangle((5,top,18,bottom),fill=(*paper,alpha),outline=(*ink,alpha))
    pen.rectangle((4,top-1,19,top+1),fill=(*wood,alpha),outline=(*ink,alpha))
    pen.rectangle((4,bottom-1,19,bottom+1),fill=(*wood,alpha),outline=(*ink,alpha))
    for y in range(top+4,bottom-1,3):
        pen.line((8,y,15-(y%2),y), fill=(*brown,alpha))
    if 2<=i<=5:
        pen.point((2,6+i),fill=(*gold,alpha))
        pen.point((21,16-i),fill=(*gold,alpha))
    atlas.paste(im,(i*24,0))
atlas.save(p/'asset/story-scroll.png')
