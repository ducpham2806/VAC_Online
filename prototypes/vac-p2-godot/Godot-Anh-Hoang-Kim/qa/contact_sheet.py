"""Storyboard using the four exact Godot-decoder PNGs on a clearly illustrative plot."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import random, re, sys
src,out,palette=map(Path,sys.argv[1:4])
colors={tuple(map(int,m.groups())) for m in re.finditer(r'^\s*(\d+)\s+(\d+)\s+(\d+)\s+#',palette.read_text(),re.M)}
assert len(colors)==64
art=[Image.open(src/f'anh_hoang_kim_0{i}.png').convert("RGBA") for i in range(1,5)]
pixels=[]
for i,im in enumerate(art,1):
    px=list(im.get_flattened_data() if hasattr(im,"get_flattened_data") else im.getdata())
    used={x[:3] for x in px if x[3]}
    assert im.size==(32,32) and {x[3] for x in px}=={0,255} and used<=colors
    pixels.append(sum(x[3]>0 for x in px))
    print(f'Frame {i}: 32×32, {len(used)} approved colors, binary alpha, {pixels[-1]} spark pixels')
assert len({im.tobytes() for im in art})==4 and pixels[0]<pixels[1]>pixels[2]>pixels[3]
print('One expansion then contraction; no repeated flashes.')
W,H=1110,525
sheet=Image.new('RGB',(W,H),'#1c2921'); d=ImageDraw.Draw(sheet)
fd=Path('/usr/share/fonts/truetype/dejavu')
def label(x,y,s,size,color='#FFF8EB',bold=False,serif=False):
    n=('DejaVuSerif' if serif else 'DejaVuSans')+('-Bold' if bold else '')+'.ttf'
    d.text((x,y),s,font=ImageFont.truetype(str(fd/n),size),fill=color)
d.rectangle((40,33,71,37),fill='#FFD166')
label(86,25,'VAC ONLINE  /  ĐIỀN TRANG ĐỢT 1',14,'#E0C79A',True)
label(40,58,'Ánh Hoàng Kim',57,bold=True,serif=True)
label(43,139,'HIỆU ỨNG 4 KHUNG · NỞ MỘT LẦN TRONG 0,5 GIÂY · TẮT TỰ ĐỘNG',15,'#E0C79A',True)
def context():
    im=Image.new("RGBA",(64,51),'#4E8222')
    q=ImageDraw.Draw(im); rng=random.Random(31)
    for k in range(37):
        x,y=rng.randrange(0,61),rng.randrange(0,48)
        q.line((x,y,x+2,y),fill=rng.choice(('#2F5F1E','#7FB800','#8AC926')))
    q.polygon(((8,16),(54,16),(63,31),(54,45),(9,45),(0,29)),fill='#6B4A32')
    for y in (21,29,37): q.line((10,y,53,y),fill='#A97B4F',width=1)
    for x,y in [(17,26),(26,33),(36,25),(45,34)]:
        q.line((x-4,y-5,x,y,x+4,y-6),fill='#3D611F',width=2)
        q.line((x+1,y+2,x+1,y-7),fill='#8AC926',width=1)
        q.line((x+3,y-3,x+5,y-6),fill='#C0C35C',width=1)
    return im
for i,(frame,title) in enumerate(zip(art,['Tụ sáng','Nở sáng','Tỏa hạt','Tan nhẹ'])):
    x=40+i*262;y=176
    d.rounded_rectangle((x,y,x+244,y+255),radius=11,fill='#302D22',outline='#6E4121',width=2)
    bg=context()
    bg.alpha_composite(frame,(16,4))
    sheet.paste(bg.resize((224,178),Image.Resampling.NEAREST).convert('RGB'),(x+10,y+10))
    label(x+12,y+202,f'{i+1:02}',12,'#FFD166',True)
    label(x+41,y+193,title,23,bold=True)
    label(x+41,y+224,f'{125*i:03}–{125*(i+1):03} ms',13,'#E0C79A')
    sheet.paste(frame,(x+205,y+206),frame)
d.line((40,463,1070,463),fill='#6E4121',width=2)
label(40,478,'Pixel từ 4 khung Godot, ruộng minh họa. Bón thường không có ánh Hoàng Kim.',15,'#E0C79A')
sheet.save(out)
