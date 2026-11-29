from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,sys
root=Path(__file__).resolve().parent.parent
src=Path(sys.argv[1]); dest=Path(sys.argv[2])
def get(n):
    return Image.open(root/'generated'/n).convert('RGBA')
parts=[Image.open(src/name).convert('RGBA') for name in ['seed-native.png','dust-native.png']]
rice=get('CROP_01_0.png'); grass=get('tile_grass_xuan.png'); dirt=get('tile_tilled_dry.png')
samples=json.loads((src/'positions.json').read_text())
assert len(samples)==8
def scene(shards,harvested):
    im=Image.new('RGBA',(64,64),'#3c341f')
    for x in (0,32):
        im.alpha_composite(grass,(x,0))
        im.alpha_composite(dirt,(x,32))
    if harvested:
        im.alpha_composite(rice,(0,15))
    for x,y,kind in shards:
        im.alpha_composite(parts[kind],(16+x-2,52+y-2))
    return im
base=scene([],False); done=scene([],True)
renders=[scene(x,True) for x in samples]
def resize(im,n):
    return im.resize((im.width*n,im.height*n),Image.Resampling.NEAREST)
paper=Image.new('RGBA',(980,524),'#2b2016')
draw=ImageDraw.Draw(paper)
def caption(x,y,s,size,c='#fff0db',bold=False):
    f=ImageFont.truetype('DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
    draw.text((x,y),s,font=f,fill=c)
caption(28,22,'VAC ONLINE / BỤI HẠT KHI GIEO',28,bold=True)
caption(29,59,'Hạt rơi và bụi đất bốc rồi tản · 8 nhịp tại 12 FPS',17,'#ffd67b')
caption(29,88,'Ô trái nhận lệnh gieo mẫu; ô bên cạnh không bị tác động.',15)
for i,(im,label) in enumerate([(base,"Chưa gieo"),(renders[0],"Nhịp 01"),(renders[2],"Nhịp 03"),(renders[4],"Nhịp 05"),(renders[6],"Nhịp 07"),(done,"Hiệu ứng tắt")]):
    x=28+(i%3)*315;y=123+(i//3)*177
    draw.rounded_rectangle((x,y,x+290,y+163),radius=10,fill='#483628',outline='#8c6245',width=2)
    caption(x+11,y+9,label,12,bold=True)
    paper.alpha_composite(resize(im,2),(x+79,y+28))
caption(28,486,'Ảnh ghép từ PNG và vị trí xuất bởi Godot; không phải ảnh GPU/thiết bị.',12,'#dabda6')
paper.convert('RGB').save(dest/'VAC-Bui-Hat-Khi-Gieo.png',optimize=True)
frames=[resize(a,4).convert('RGB') for a in [base,*renders,done]]
duration=[350]+[round((i+1)*1000/12)-round(i*1000/12) for i in range(8)]+[350]
path=dest/'VAC-Bui-Hat-Khi-Gieo-demo.webp'
frames[0].save(path,save_all=True,append_images=frames[1:],duration=duration,loop=0,lossless=True)
reopen=Image.open(path)
assert reopen.n_frames==len(frames)
for i,cv in enumerate(frames):
    reopen.seek(i); reopen.load()
    assert reopen.info['duration']==duration[i] and reopen.convert('RGB').tobytes()==cv.tobytes()
print(f'WebP decoded {reopen.n_frames} lossless projections, {sum(duration)} ms including holds.')
