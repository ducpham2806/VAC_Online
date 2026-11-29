from pathlib import Path
from PIL import Image, ImageDraw

base=Path(__file__).resolve().parents[1]
colors={tuple(map(int,p[:3])) for line in (base/'fixtures/vac_base.gpl').read_text().splitlines() if (p:=line.split()) and p[0].isdigit()}
warm=(255,248,235); milky=(243,227,195); soft=(224,199,154)
assert {warm,milky,soft}<=colors
width,height,count=24,28,8
sheet=Image.new("RGBA",(width*count,height))
for n in range(count):
    img=Image.new("RGBA",(width,height)); d=ImageDraw.Draw(img)
    for offset in (0,4):
        f=(n+offset)%count
        y=26-f*2.3
        x=(13 if offset==0 else 11)+(f//2)*(1 if offset==0 else -1)
        top=round(y); r=1+(f>=2)+(f>=5)
        alpha=[176,211,203,185,160,122,78,46][f]
        d.ellipse((x-r,top-r,x+r+1,top+r),fill=soft+(alpha,))
        d.polygon([(x-r+1,top),(x,top-r),(x+r-1,top-r+1),(x+r,top+1),(x,top+1)],fill=milky+(alpha,))
        if f<5:d.point((x,top-r+1),fill=warm+(alpha,))
    sheet.paste(img,(n*width,0))
sheet.save(base/'asset/steam-atlas.png')
