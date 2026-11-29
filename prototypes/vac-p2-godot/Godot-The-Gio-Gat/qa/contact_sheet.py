"""Checks stock palette then composes a review sheet from actual Godot-decoded pixels."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import random, re, sys
src,out,palette=map(Path,sys.argv[1:4])
colors={tuple(map(int,m.groups())) for m in re.finditer(r'^\s*(\d+)\s+(\d+)\s+(\d+)\s+#',palette.read_text(),re.M)}
assert len(colors)==64
art=[Image.open(src/f'{x}.png').convert("RGBA") for x in ('dang_lon','den_gio')]
for img in art:
    px=list(img.getdata()); ink={p[:3] for p in px if p[3]}
    assert img.size==(32,32) and {p[3] for p in px}=={0,255} and ink<=colors and (0,0,0) not in ink
    assert (61,35,20) in ink
    print(f'32×32, {len(ink)} official colors, binary alpha, warm outline')
assert art[0].getchannel('A').tobytes()==art[1].getchannel('A').tobytes()
assert art[0].tobytes()!=art[1].tobytes()
print("same silhouette and pivot; glyph difference confirmed.")
N=Image.Resampling.NEAREST
sheet=Image.new('RGB',(1120,660),'#271F18')
d=ImageDraw.Draw(sheet)
fontdir=Path('/usr/share/fonts/truetype/dejavu')
def label(x,y,data,sz,ink='#FFF8EB',bold=False,serif=False):
    n=('DejaVuSerif' if serif else 'DejaVuSans')+('-Bold' if bold else '')+'.ttf'
    d.text((x,y),data,font=ImageFont.truetype(str(fontdir/n),sz),fill=ink)
d.rectangle((43,35,75,38),fill='#FFD166')
label(91,27,'VAC ONLINE  /  VƯỜN ĐỢT 1',14,'#E0C79A',True)
label(42,59,'Thẻ giờ gặt',60,'#FFF8EB',True,True)
label(44,150,'HAI BIỂU TRƯNG ĐỌC THEO HÌNH, KHÔNG DỰA RIÊNG VÀO MÀU.',15,'#E0C79A',True)
label(925,115,'32 × 32 PX',15,'#FFD166',True)

def plot(stage):
    im=Image.new('RGBA',(79,65),'#4E8222')
    q=ImageDraw.Draw(im); rng=random.Random(313)
    q.polygon([(10,18),(72,18),(77,34),(70,58),(5,58),(3,39)],fill='#6B4A32')
    for y in (23,30,39,49):
        q.line((11,y,67,y),fill='#A97B4F',width=2)
        for x in range(13,62,8):
            j=rng.randint(0,3)
            q.rectangle((x+j,y+3,x+j+2,y+3),fill='#C99E67')
    if stage != 2:
        for x,y in [(15,27),(24,29),(54,28),(63,28),(13,43),(22,46),(54,46),(64,44)]:
            c='#7FB800' if stage==0 else '#E09F00'
            q.line((x,y+3,x,y-2),fill='#2F5F1E',width=1)
            q.rectangle((x-2,y-1,x+2,y),fill=c)
            q.point((x,y-3),fill='#B8F272' if stage==0 else '#FFF3B0')
    return im

panels=[
 ('01','Đang lớn','Đồng hồ cát · chưa tới giờ'),
 ('02','Đến giờ gặt','Bông lúa · đúng hạn'),
 ('03','Ô đã trống','Không còn thẻ sau khi thu')
]
for i,(n,headline,description) in enumerate(panels):
    x=43+346*i; y=192
    d.rounded_rectangle((x,y,x+336,y+380),radius=12,fill='#3F3224',outline='#6E4121',width=2)
    pic=plot(i)
    if i<2: pic.alpha_composite(art[i],(23,18))
    sheet.paste(pic.resize((316,260),N).convert("RGB"),(x+10,y+10))
    label(x+15,y+290,n,13,'#FFD166',True)
    label(x+46,y+283,headline,23,'#FFF8EB',True)
    label(x+15,y+330,description,14,'#E0C79A')
    if i<2: sheet.paste(art[i],(x+285,y+283),art[i])
d.line((44,606,1070,606),fill='#6E4121',width=2)
label(44,622,'Ảnh ghép kiểm hình: pixel từ Godot, ruộng minh họa; không phải ảnh màn chơi.',15,'#E0C79A')
sheet.save(out)
