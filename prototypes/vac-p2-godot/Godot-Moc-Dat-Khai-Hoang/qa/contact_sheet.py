"""Use the actual Godot-decoder PNGs and an expressly illustrative map."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import random, re, sys
src,out,palette=map(Path,sys.argv[1:4])
colors={tuple(map(int,m.groups())) for m in re.finditer(r'^\s*(\d+)\s+(\d+)\s+(\d+)\s+#',palette.read_text(),re.M)}
assert len(colors)==64
art=[Image.open(src/f'{x}.png').convert("RGBA") for x in ('dat_hoang','ruong_mo')]
for im in art:
    px=[im.getpixel((x,y)) for x in range(im.width) for y in range(im.height)]
    used={x[:3] for x in px if x[3]}
    assert im.size==(32,32) and {x[3] for x in px}=={0,255} and used<=colors and (0,0,0) not in used
    assert (61,35,20) in used
    print(f'32×32; {len(used)} approved colors; binary alpha; warm outline')
assert art[0].getchannel('A').tobytes()==art[1].getchannel('A').tobytes()
assert art[0].tobytes()!=art[1].tobytes()
print("same silhouette and pivot; glyph difference confirmed.")
N=Image.Resampling.NEAREST
sheet=Image.new('RGB',(1120,718),'#1C2921')
d=ImageDraw.Draw(sheet)
fontdir=Path('/usr/share/fonts/truetype/dejavu')
def label(x,y,data,sz,ink='#FFF8EB',bold=False,serif=False):
    n=('DejaVuSerif' if serif else 'DejaVuSans')+('-Bold' if bold else '')+'.ttf'
    d.text((x,y),data,font=ImageFont.truetype(str(fontdir/n),sz),fill=ink)
d.rectangle((43,35,75,38),fill='#FFD166')
label(91,27,'VAC ONLINE  /  ĐIỀN TRANG ĐỢT 1',14,'#E0C79A',True)
label(42,59,'Mốc đất khai hoang',53,'#FFF8EB',True,True)
label(44,138,'DẤU BỤI RỄ VÀ LUỐNG ĐẤT  ·  PHÂN BIỆT BẰNG HÌNH',15,'#E0C79A',True)
label(925,128,'32 × 32 PX',15,'#FFD166',True)
def background(opened):
    im=Image.new('RGBA',(111,76),'#4E8222')
    q=ImageDraw.Draw(im); rng=random.Random(42)
    for i in range(78):
        x,y=rng.randrange(0,107),rng.randrange(0,73)
        q.line((x,y,x+rng.randrange(1,4),y),fill=rng.choice(('#7FB800','#2F5F1E','#8AC926')))
    q.polygon([(20,20),(83,20),(99,35),(91,63),(15,63),(9,41)],fill='#6B4A32')
    if opened:
        for y in (25,33,41,49,57):
            q.line((22,y,84,y),fill='#A97B4F',width=2)
            for x in (26,38,53,65,73):
                q.line((x+rng.randrange(-2,4),y+4,x+4,y+4),fill='#E6C79C')
    else:
        for x,y in [(14,34),(23,42),(26,26),(71,28),(82,45),(88,54),(24,57),(69,56)]:
            q.line([(x-5,y+3),(x,y),(x+5,y+2)],fill='#3D2314',width=2)
            q.line([(x-1,y),(x-3,y-3)],fill='#A0673A',width=2)
            q.rectangle((x+4,y+3,x+7,y+4),fill='#C99E67')
    return im
for i,(n,title,description) in enumerate([('01','Đất hoang','Dấu bụi rễ · chưa có ô ruộng'),('02','Ruộng đã mở','Mầm và luống · đã có ô ruộng')]):
    x=43+535*i; y=183
    d.rounded_rectangle((x,y,x+495,y+417),radius=14,fill='#302D22',outline='#6E4121',width=2)
    pic=background(bool(i)); pic.alpha_composite(art[i],(38,27))
    sheet.paste(pic.resize((444,304),N).convert("RGB"),(x+25,y+19))
    label(x+26,y+354,n,13,'#FFD166',True)
    label(x+60,y+342,title,28,'#FFF8EB',True)
    label(x+60,y+387,description,16,'#E0C79A')
    sheet.paste(art[i],(x+432,y+345),art[i])
d.line((44,638,1070,638),fill='#6E4121',width=2)
label(44,657,'Ảnh ghép kiểm hình: pixel từ Godot, ruộng minh họa; không phải ảnh màn chơi.',16,'#E0C79A')
label(44,686,'Gỗ lim  /  thẻ giấy dó   ·   mẫu 4× và 1×',14,'#E0C79A')
sheet.save(out)
