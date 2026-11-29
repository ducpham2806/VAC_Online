"""Lossless sprite contact and loop from verified Godot coordinates and source scenery."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,re,sys
p=Path(__file__).resolve().parents[1]
qa,out=map(Path,sys.argv[1:3])
data=json.loads((qa/'frames.json').read_text())
glyph=Image.open(qa/'dom_dom.png').convert('RGBA')
colors={tuple(map(int,m.groups())) for m in re.finditer(r'^\s*(\d+)\s+(\d+)\s+(\d+)\s+#',(p/'qa/vac_base.gpl').read_text(),re.M)}
rgba=tuple(glyph.get_flattened_data() if hasattr(glyph,'get_flattened_data') else glyph.getdata())
approved={v[:3] for v in rgba if v[3]}
assert len(colors)==64 and glyph.size==(8,8) and {v[3] for v in rgba}=={0,255}
assert len(approved)==4 and approved<=colors
print('8×8; four approved palette colors; transparent SVG decoder output.')
scale=Image.Resampling.NEAREST
def source(name): return Image.open(p/'pinned'/name).convert('RGBA')
base=Image.new('RGBA',(160,128))
grass=source('tile_grass_xuan.png'); tree=source('tree_0.png')
assert grass.size==(32,32) and tree.size==(96,112)
for y in range(4):
    for x in range(5): base.alpha_composite(grass,(x*32,y*32))
base.alpha_composite(tree,(32,4))
rgb=data['tint'].lstrip('#')
tm=[int(rgb[ix:ix+2],16) for ix in (0,2,4)]
r,g,b,a=base.split()
base=Image.merge('RGBA',tuple(x.point(lambda v,k=k: int(v*k/255+.5)) for x,k in zip((r,g,b),tm))+(a,))
frames=[]
for f in data['frames']:
    assert len(f)==9
    sheet=base.copy()
    for x,y,opacity in f:
        layer=glyph.copy()
        layer.putalpha(layer.getchannel('A').point(lambda v:int(v*opacity+.5)))
        sheet.alpha_composite(layer,(x,y))
    frames.append(sheet.resize((480,384),scale).convert('RGB'))
assert len(frames)==48 and len({x.tobytes() for x in frames})==48
dur=[83,83,84]*16
movie=out/'VAC-Dom-Dom-4s.webp'
frames[0].save(movie,save_all=True,append_images=frames[1:],duration=dur,loop=0,lossless=True)
with Image.open(movie) as check:
    assert check.n_frames==48 and len(dur)==48 and sum(dur)==4000
    for i in range(48):
        check.seek(i);check.load()
        assert check.info['duration']==dur[i] and check.convert('RGB').tobytes()==frames[i].tobytes()
print('48 unique exact WebP pixels/frame, native phase loop, decoded frame durations sum to 4000 ms.')
S=Image.new('RGB',(1100,652),'#202c22'); d=ImageDraw.Draw(S)
fd=Path('/usr/share/fonts/truetype/dejavu')
def tx(x,y,text,size,color='#fff8eb',bold=False,serif=False):
    f=('DejaVuSerif' if serif else 'DejaVuSans')+('-Bold' if bold else '')+'.ttf'
    d.text((x,y),text,font=ImageFont.truetype(str(fd/f),size),fill=color)
d.rectangle((42,32,69,36),fill='#FFD166')
tx(83,22,'VAC ONLINE  /  VFX ĐỢT 1',14,'#E0C79A',True)
tx(41,54,'Đom đóm ven bờ',51,bold=True,serif=True)
tx(45,128,'8×8 PX · 9 ĐIỂM LỆCH NHỊP · 48 KHUNG TRONG 4 GIÂY',16,'#e0c79a',True)
for i,(title,img) in enumerate([('Nền tham chiếu',base.resize((480,384),scale).convert('RGB')),('Hiệu ứng sáng dịu',frames[7])]):
    x=42+527*i
    d.rounded_rectangle((x,165,x+490,592),11,fill='#302C22',outline='#6E4121',width=2)
    S.paste(img,(x+5,170))
    tx(x+14,561,title,19,bold=True)
tx(45,613,'Cỏ Xuân và Cây đa dùng đúng PNG gốc, thêm sắc tối chỉ trong cảnh xem thử.',16,'#E0C79A')
S.save(out/'VAC-Dom-Dom-v1.png')
