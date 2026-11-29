"""Use the actual Godot-decoder PNGs and an expressly illustrative map."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import random, re, sys
src,out,palette=map(Path,sys.argv[1:4])
colors={tuple(map(int,m.groups())) for m in re.finditer(r'^\s*(\d+)\s+(\d+)\s+(\d+)\s+#',palette.read_text(),re.M)}
assert len(colors)==64
art=[Image.open(src/f'{x}.png').convert("RGBA") for x in ('thieu_hang','du_hang')]
for im in art:
    px=[im.getpixel((x,y)) for x in range(im.width) for y in range(im.height)]
    used={x[:3] for x in px if x[3]}
    assert im.size==(32,32) and {x[3] for x in px}=={0,255} and used<=colors and (0,0,0) not in used
    assert (61,35,20) in used
    print(f'32×32; {len(used)} approved colors; binary alpha; warm outline')
assert art[0].getchannel('A').tobytes()!=art[1].getchannel('A').tobytes()
assert art[0].getchannel('A').crop((0,17,32,32)).tobytes()==art[1].getchannel('A').crop((0,17,32,32)).tobytes()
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
label(42,59,'Thẻ sọt HTX',53,'#FFF8EB',True,True)
label(44,138,'SỌT TRE VÀ THẺ GIẤY  ·  PHÂN BIỆT BẰNG HÌNH',15,'#E0C79A',True)
label(925,128,'32 × 32 PX',15,'#FFD166',True)
def background(_):
    im=Image.new('RGBA',(111,76),'#806035')
    q=ImageDraw.Draw(im); rng=random.Random(74)
    for y in range(1, 76, 11):
        q.rectangle((0,y,110,y+10), fill=rng.choice(('#A97B4F','#886543','#9C7445','#997346')))
        q.line((0,y,110,y), fill='#634528')
        for _ in range(7):
            ox=rng.randrange(0,103); oy=y+rng.randrange(2,10)
            q.line((ox,oy,ox+rng.randrange(2,9),oy),fill=rng.choice(('#84613A','#785332','#A58053')))
    for x in (4,97):
        q.rectangle((x,19,x+13,58), fill='#614326', outline='#422C1B')
        q.line((x,30,x+13,30),fill='#91643C'); q.line((x,45,x+13,45),fill='#91643C')
    q.ellipse((30,50,77,61),fill='#644522')
    return im
for i,(n,title,description) in enumerate([('01','Còn thiếu','Sọt vơi và dấu gạch'),('02','Đủ hàng','Sọt đầy và dấu tích; chưa giao')]):
    x=43+535*i; y=183
    d.rounded_rectangle((x,y,x+495,y+417),radius=14,fill='#302D22',outline='#6E4121',width=2)
    pic=background(bool(i)); pic.alpha_composite(art[i],(38,27))
    sheet.paste(pic.resize((444,304),N).convert("RGB"),(x+25,y+19))
    label(x+26,y+354,n,13,'#FFD166',True)
    label(x+60,y+342,title,28,'#FFF8EB',True)
    label(x+60,y+387,description,16,'#E0C79A')
    sheet.paste(art[i],(x+432,y+345),art[i])
d.line((44,638,1070,638),fill='#6E4121',width=2)
label(44,657,'Ảnh ghép kiểm hình: pixel từ Godot, sàn HTX minh họa; không phải ảnh màn chơi.',16,'#E0C79A')
label(44,686,'Sọt tre  /  thẻ giấy   ·   mẫu 4× và 1×   ·   phiếu hết hiệu lực không hiện thẻ.',14,'#E0C79A')
sheet.save(out)
