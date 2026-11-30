from pathlib import Path
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parents[1]
palette = []
for ln in (root/"fixtures/vac_base.gpl").read_text().splitlines():
    if ln and ln[0].isspace() and ln.strip()[0].isdigit():
        palette.append(tuple(map(int, ln.split()[:3])))
colors = [min(palette, key=lambda c: sum((a-b)**2 for a,b in zip(c, ref))) for ref in [(61,35,20),(244,192,52),(255,240,160)]]
atlas = Image.new("RGBA",(256,32))
for i in range(8):
    frame=Image.new("RGBA",(32,32)); d=ImageDraw.Draw(frame); r=5+i
    d.ellipse((14-r,15-r,14+r,15+r),outline=(*colors[0],220),width=3)
    d.arc((14-r,15-r,14+r,15+r),-120+i*15,130+i*15,fill=(*colors[1],220),width=2)
    for x,y in [(14+r,8),(15-r,17),(19,15+r)]:
        d.line((x-2,y,x+2,y),fill=(*colors[2],235)); d.line((x,y-2,x,y+2),fill=(*colors[2],235))
    atlas.paste(frame,(i*32,0))
atlas.save(root/"fixtures/sale-spark.png",optimize=True)
