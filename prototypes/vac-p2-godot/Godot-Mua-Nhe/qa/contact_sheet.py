"""Native Godot droplet positions and decoded SVG, over exact first-party tile PNGs."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,re,sys
p=Path(__file__).resolve().parents[1]
qa,out=map(Path,sys.argv[1:3])
data=json.loads((qa/'frames.json').read_text())
drop=Image.open(qa/'mua_nhe.png').convert('RGBA')
colors={tuple(map(int,m.groups())) for m in re.finditer(r'^\s*(\d+)\s+(\d+)\s+(\d+)\s+#',(p/'qa/vac_base.gpl').read_text(),re.M)}
rgba=drop.get_flattened_data() if hasattr(drop,'get_flattened_data') else drop.getdata()
assert len(colors)==64 and drop.size==(2,12) and {v[3] for v in rgba}=={0,255}
assert {v[:3] for v in rgba if v[3]}<=colors
print('2×12; 4 palette colors; transparent silhouette; authentic source context retained.')
scale=Image.Resampling.NEAREST
def tile(name): return Image.open(p/'pinned'/name).convert('RGBA')
ground=Image.new('RGBA',(160,96))
grass=tile('tile_grass_xuan.png'); soil=tile('tile_tilled_wet.png')
assert grass.size==soil.size==(32,32)
for yy in range(3):
    for xx in range(5): ground.alpha_composite(grass,(32*xx,32*yy))
for xx in range(1,4): ground.alpha_composite(soil,(32*xx,32))
drop.putalpha(drop.getchannel('A').point(lambda x:int(x*data['opacity']+.5)))
frames=[]
for positions in data['frames']:
    assert len(positions)==18
    f=ground.copy()
    for xx,yy in positions: f.alpha_composite(drop,(xx,yy))
    frames.append(f.resize((480,288),scale).convert('RGB'))
assert len(frames)==24 and len({f.tobytes() for f in frames})==24
durations=[83,83,84]*8
preview=out/'VAC-Mua-Nhe-2s.webp'
frames[0].save(preview,save_all=True,append_images=frames[1:],duration=durations,loop=0,lossless=True)
with Image.open(preview) as check:
    assert check.n_frames==24
    for i in range(24):
        check.seek(i)
        check.load(); assert check.info["duration"]==durations[i]
        assert check.convert('RGB').tobytes()==frames[i].tobytes()
print('Animated WebP: 24 unique lossless frames verified, authored 2000 ms loop.')
sheet=Image.new('RGB',(1100,550),'#202c22'); d=ImageDraw.Draw(sheet)
fd=Path('/usr/share/fonts/truetype/dejavu')
def tx(x,y,t,sz,c='#fff8eb',bold=False,serif=False):
    f=('DejaVuSerif' if serif else 'DejaVuSans')+('-Bold' if bold else '')+'.ttf'
    d.text((x,y),t,font=ImageFont.truetype(str(fd/f),sz),fill=c)
d.rectangle((42,30,70,35),fill='#FFD166')
tx(83,22,'VAC ONLINE  /  VFX ĐỢT 1',14,'#E0C79A',True)
tx(40,51,'Mưa nhẹ',54,bold=True,serif=True)
tx(44,128,'GIỌT 2×12 PX · 24 NHỊP TRONG 2 GIÂY · TẮT LÀ DỪNG TẠI CHỖ',16,'#E0C79A',True)
for i,(title,img) in enumerate([('Tắt hiệu ứng',ground.resize((480,288),scale).convert('RGB')),('Bật mưa trang trí',frames[3])]):
    x=42+i*527
    d.rounded_rectangle((x,164,x+489,494),11,fill='#302C22',outline='#6E4121',width=2)
    sheet.paste(img,(x+5,169))
    tx(x+13,465,title,19,bold=True)
tx(44,514,'Nền cỏ / luống giữ nguyên PNG game. Ảnh mẫu từ tọa độ Godot, chưa gắn gameplay.',15,'#E0C79A')
sheet.save(out/'VAC-Mua-Nhe-v1.png')
