"""Compose contact sheet from actual Godot decoder PNGs. Requires Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import random, sys

P=Path(sys.argv[1]); OUT=Path(sys.argv[2])
a=Image.open(P/'cho.png').convert('RGBA')
b=Image.open(P/'du.png').convert('RGBA')
N=Image.Resampling.NEAREST
edition=Image.new("RGB",(1120,720),"#152C24")
d=ImageDraw.Draw(edition)
def font(size,bold=False,serif=False):
    root=Path('/usr/share/fonts/truetype/dejavu')
    return ImageFont.truetype(str(root/(('DejaVuSerif' if serif else 'DejaVuSans')+('-Bold' if bold else '')+'.ttf')),size)
def line(x,y,msg,size,ink='#FFF8EB',bold=False,serif=False):
    d.text((x,y),msg,font=font(size,bold,serif),fill=ink)
d.rectangle((44,36,78,39),fill="#FFD166")
line(94,28,"VAC ONLINE  /  NGHIÊN CỨU ĐẠO CỤ",14,"#E0C79A",True)
line(43,57,"Bảng bờ ao",61,"#FFF8EB",True,True)
line(47,146,"CHƯƠNG 2  ·  TÍN HIỆU CHỜ / ĐỦ BÙN",15,"#E0C79A",True)
line(915,124,"32 × 32 PX",15,"#B8F272",True)

def patch():
    m=Image.new("RGB",(112,78),"#4E8222")
    k=ImageDraw.Draw(m); rr=random.Random(12)
    # Shore forms an offset stair, with stylized water on the far edge.
    k.polygon([(0,0),(112,0),(112,23),(90,23),(90,30),(70,30),(70,35),(0,35)],fill="#1D5F6E")
    k.line([(0,35),(70,35),(70,30),(90,30),(90,23),(111,23)],fill="#80DEEA",width=2)
    k.line([(0,39),(70,39),(70,34),(90,34),(90,27),(111,27)],fill="#A97B4F",width=7)
    for _ in range(78):
        x,y=rr.randrange(2,107),rr.randrange(45,75)
        ink=rr.choice(("#7FB800","#2F5F1E","#8AC926"))
        k.rectangle((x,y,x+rr.randrange(0,3),y),fill=ink)
    for _ in range(25):
        x,y=rr.randrange(3,105),rr.randrange(2,20)
        k.rectangle((x,y,x+rr.randrange(2,7),y),fill=rr.choice(("#2E8B8D","#2EC4B6")))
    k.rectangle((24,28,27,29),fill="#CDEFF2")
    return m.convert("RGBA")

def board(x, n, title, desc, art, badge):
    y=180
    d.rounded_rectangle((x,y,x+498,y+420),radius=14,fill="#213B30",outline='#4E8222',width=1)
    d.rounded_rectangle((x+19,y+17,x+478,y+341),radius=10,fill="#10261E")
    p=patch()
    p.alpha_composite(art,(40,28))
    edition.paste(p.resize((448,312),N).convert("RGB"),(x+25,y+23))
    line(x+22,y+357,n,14,badge,True)
    line(x+53,y+350,title,27,"#FFF8EB",True)
    line(x+53,y+389,desc,15,"#E0C79A")
    d.rounded_rectangle((x+429,y+360,x+474,y+405),radius=8,fill="#10261E")
    edition.paste(art,(x+435,y+366),art)

board(45,"01","Chờ bùn","Gạch ngang · còn chờ vét",a,"#E0C79A")
board(577,"02","Đủ bùn","Dấu tích · đã đủ để vét",b,"#B8F272")
d.rectangle((45,633,1075,634),fill="#4E8222")
line(46,650,"Ảnh ghép kiểm hình: pixel từ Godot + bờ ao minh họa; không phải ảnh gameplay.",16,"#F3E3C3")
line(46,679,"Mẫu 4× và 1×   •   gỗ lim / tre / giấy dó   •   hai trạng thái không dựa riêng vào màu",14,"#E0C79A")
edition.save(OUT)
