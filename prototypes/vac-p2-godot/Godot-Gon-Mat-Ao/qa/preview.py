from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageChops
import json, sys, re
root=Path(__file__).resolve().parent.parent
frames=json.loads(Path(sys.argv[1]).read_text())
dest=Path(sys.argv[2]);dest.mkdir(parents=True,exist_ok=True)
assert len(frames)==24
stock=(root/'pinned/estate_features.tscn.txt').read_text()
shapes=re.findall(r'\[node name="(?:Center|Edges|Corners)" type="ColorRect" parent="Pond/Water"\]\noffset_left = (-?[\d.]+)\noffset_top = (-?[\d.]+)\noffset_right = (-?[\d.]+)(?:\noffset_bottom = (-?[\d.]+))?',stock)
assert len(shapes)==3
palette=['#1D5F6E','#80DEEA','#CDEFF2']
grass=Image.open(root/'pinned/tile_grass_xuan.png').convert('RGB')
grass=ImageChops.multiply(grass,Image.new('RGB',grass.size,(168,184,128)))
def paint(cells):
    im=Image.new('RGB',(192,128),'#2E8B8D')
    for x in range(0,192,32):
        for y in range(0,128,32):
            im.paste(grass,(x,y))
    dr=ImageDraw.Draw(im)
    for l,t,r,b in shapes:
        dr.rectangle((int(float(l))+96,int(float(t))+128,int(float(r))+95,int(float(b or 0))+127),fill='#2E8B8D')
    for x,y,i in cells:
        dr.point((x+96,y+128),fill=palette[i])
    return im
native=[paint(cells) for cells in frames]
def render(im):
    return im.resize((384,256),Image.Resampling.NEAREST)
poster=Image.new('RGB',(904,716),'#261b15')
dr=ImageDraw.Draw(poster)
def txt(x,y,s,size, color='#f8e8d3',bold=False):
    family='DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'
    dr.text((x,y),s,font=ImageFont.truetype(family,size),fill=color)
txt(25,20,'VAC ONLINE / GỢN MẶT AO',30,bold=True)
txt(26,62,'Ba cụm lệch pha · 12 nhịp/giây · chu kỳ 2 giây',17,'#a9dede')
txt(26,89,'Chỉ là lớp chuyển động mặt ao, không có tín hiệu cá cắn câu.',14)
for j,i in enumerate([0,6,12,18]):
    x=25+j%2*432; y=132+j//2*278
    dr.rounded_rectangle((x,y,x+408,y+272),radius=10,fill='#413125',outline='#745c48',width=2)
    poster.paste(render(native[i]),(x+12,y+8))
    dr.rectangle((x+5,y+8,x+124,y+33),fill='#413125')
    txt(x+14,y+11,f'NHỊP {i+1:02d}',12,'#ffe4bd',True)
txt(25,692,'Bản chiếu từ dữ liệu Godot, không phải ảnh màn hình trên thiết bị.',12,'#d8c1ac')
poster.save(dest/'VAC-Gon-Mat-Ao.png',optimize=True)
dur=[round((i+1)*1000/12)-round(i*1000/12) for i in range(24)]
unique=[]; elapsed=[]
for i,im in enumerate(native):
    im=render(im)
    if unique and unique[-1].tobytes()==im.tobytes():
        elapsed[-1]+=dur[i]
    else:
        unique.append(im); elapsed.append(dur[i])
p=dest/'VAC-Gon-Mat-Ao-2s.webp'
unique[0].save(p,save_all=True,append_images=unique[1:],duration=elapsed,lossless=True,loop=0)
r=Image.open(p)
assert r.n_frames==len(unique)
real=[]
for i,u in enumerate(unique):
    r.seek(i);r.load()
    assert r.convert('RGB').tobytes()==u.tobytes()
    real.append(r.info['duration'])
assert real==elapsed and sum(real)==2000
print(f'WebP decoded exact: {r.n_frames} rendered frames, 24 original ticks, {sum(real)} ms.')
