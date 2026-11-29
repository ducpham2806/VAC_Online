"""Use the actual Godot-decoder PNGs and an expressly illustrative map."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import random, re, sys
src,out,palette=map(Path,sys.argv[1:4])
colors={tuple(map(int,m.groups())) for m in re.finditer(r'^\s*(\d+)\s+(\d+)\s+(\d+)\s+#',palette.read_text(),re.M)}
assert len(colors)==64
art=[Image.open(src/f'{x}.png').convert("RGBA") for x in ('nhieu_lua','lua_cuoi')]
for im in art:
    px=[im.getpixel((x,y)) for x in range(im.width) for y in range(im.height)]
    used={x[:3] for x in px if x[3]}
    assert im.size==(32,32) and {x[3] for x in px}=={0,255} and used<=colors and (0,0,0) not in used
    assert (61,35,20) in used
    print(f'32×32; {len(used)} approved colors; binary alpha; warm outline')
assert art[0].getchannel('A').tobytes()!=art[1].getchannel('A').tobytes()
assert art[0].getchannel('A').crop((0,21,32,32)).tobytes()==art[1].getchannel('A').crop((0,21,32,32)).tobytes()
assert art[0].tobytes()!=art[1].tobytes()
print("fixed base and pivot; outline and glyph both differ.")
N=Image.Resampling.NEAREST
sheet=Image.new('RGB',(1120,718),'#1C2921')
d=ImageDraw.Draw(sheet)
fontdir=Path('/usr/share/fonts/truetype/dejavu')
def label(x,y,data,sz,ink='#FFF8EB',bold=False,serif=False):
    n=('DejaVuSerif' if serif else 'DejaVuSans')+('-Bold' if bold else '')+'.ttf'
    d.text((x,y),data,font=ImageFont.truetype(str(fontdir/n),sz),fill=ink)
d.rectangle((43,35,75,38),fill='#FFD166')
label(91,27,'VAC ONLINE  /  ĐIỀN TRANG ĐỢT 1',14,'#E0C79A',True)
label(42,59,'Dấu rổ trứng Gà Ri',53,'#FFF8EB',True,True)
label(44,138,'RỔ RƠM VÀ TRỨNG  ·  PHÂN BIỆT BẰNG HÌNH',15,'#E0C79A',True)
label(925,128,'32 × 32 PX',15,'#FFD166',True)
def background(_):
    im=Image.new('RGBA',(111,76),'#C99E67')
    q=ImageDraw.Draw(im); rng=random.Random(13)
    q.rectangle((0,0,110,18),fill='#C88A4B')
    q.line((0,15,110,15),fill='#6E4121',width=3)
    for i in (10,38,64,93):
        q.rectangle((i,1,i+4,24),fill='#6E4121')
        q.line((i+1,1,i+1,21),fill='#E6C79C')
    for _ in range(48):
        x,y=rng.randrange(0,107),rng.randrange(19,75)
        q.line((x,y,x+rng.randrange(1,6),y),fill=rng.choice(('#A97B4F','#E6C79C','#E0C79A')))
    q.ellipse((29,48,80,64),fill='#B88452')
    return im
for i,(n,title,description) in enumerate([('01','Còn nhiều lứa','Hai trứng: biểu tượng, không phải 2 quả thu'),('02','Lứa cuối','Một trứng: chỉ còn một lứa')]):
    x=43+535*i; y=183
    d.rounded_rectangle((x,y,x+495,y+417),radius=14,fill='#302D22',outline='#6E4121',width=2)
    pic=background(bool(i)); pic.alpha_composite(art[i],(38,27))
    sheet.paste(pic.resize((444,304),N).convert("RGB"),(x+25,y+19))
    label(x+26,y+354,n,13,'#FFD166',True)
    label(x+60,y+342,title,28,'#FFF8EB',True)
    label(x+60,y+387,description,16,'#E0C79A')
    sheet.paste(art[i],(x+432,y+345),art[i])
d.line((44,638,1070,638),fill='#6E4121',width=2)
label(44,657,'Ảnh ghép kiểm hình: pixel từ Godot, sân chuồng minh họa; không phải ảnh màn chơi.',16,'#E0C79A')
label(44,686,'Mẫu 4× / 1×   ·   Ô chưa đến hạn, ô trống hoặc chuồng khóa đều ẩn biểu tượng.',14,'#E0C79A')
sheet.save(out)
