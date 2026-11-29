from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,math,sys
from xml.etree import ElementTree as ET
root=Path(__file__).resolve().parent.parent
d=Path(sys.argv[2]); d.mkdir(parents=True,exist_ok=True)
samples=json.loads(Path(sys.argv[1]).read_text())
atlas=Image.new('RGBA',(60,8)); draw=ImageDraw.Draw(atlas)
for r in ET.parse(root/'asset/bot_ca_noi.svg').iter('{http://www.w3.org/2000/svg}rect'):
    draw.point((int(r.attrib['x']),int(r.attrib['y'])),fill=r.attrib['fill'])
source={}
for pose in samples:
    source.setdefault(pose['tex'],Image.open(root/pose['tex'].replace('res://','')).convert('RGBA'))
mint='#2e8b8d'
grass=Image.open(root/'generated/tile_grass_xuan.png').convert('RGBA')
def sample_frame(s,foam):
    im=Image.new('RGBA',(64,64))
    for x in range(2):
        for y in range(2):
            im.alpha_composite(grass,(x*32,y*32))
    draw=ImageDraw.Draw(im);draw.rectangle((3,6,60,58),fill=mint)
    layer=Image.new('RGBA',im.size); l=ImageDraw.Draw(layer)
    x=42 if s['state']=='SURFACE' else 22
    r=5+(s['elapsed']%2)*2
    opacity=round(255*(0.35 if s['state']=='SUBMERGED' else 0.7*(1.0-s['progress'])))
    l.ellipse((round(x-r),round(43-r*0.3),round(x+r),round(43+r*0.3)),outline=(243,227,195,opacity))
    im.alpha_composite(layer)
    if s['alpha']>0.0:
        fish=source[s['tex']].copy()
        fish.putalpha(fish.getchannel('A').point(lambda x:round(x*s['alpha'])))
        body=Image.new('RGBA',(64,64))
        body.alpha_composite(fish,(32-fish.width//2,26-fish.height//2))
        body=body.rotate(-math.degrees(s['angle']),Image.Resampling.NEAREST)
        im.alpha_composite(body,(round(s['x']),round(s['y'])))
    if foam and s['foam']>=0:
        i=s['foam']
        im.alpha_composite(atlas.crop((i*12,0,i*12+12,8)),(36,39))
    return im
def scale(im,n):
    return im.resize((im.width*n,im.height*n),Image.Resampling.NEAREST)
sheet=Image.new('RGBA',(1116,492),'#261b15'); draw=ImageDraw.Draw(sheet)
def text(x,y,msg,sz,col='#f8e8d3',bold=False):
    font=ImageFont.truetype('DejaVuSans'+('-Bold' if bold else '')+'.ttf',sz)
    draw.text((x,y),msg,font=font,fill=col)
text(28,25,'VAC ONLINE / BỌT CÁ RÔ NỔI',28,bold=True)
text(28,62,'5 khung 12×8 · chỉ khi đã thấy cá nổi, không báo tới lứa.',17,'#9ce2ea')
text(28,124,'Gốc',13,bold=True); text(28,268,'Thêm bọt',13,'#a9f2ef',True)
for i in range(5):
    s=next(x for x in samples if x['foam']==i)
    x=123+i*191
    draw.rounded_rectangle((x-10,102,x+143,420),9,fill='#413125',outline='#765b46',width=2)
    text(x,114,'KHUNG %02d'%(i+1),12,bold=True)
    sheet.alpha_composite(scale(sample_frame(s,False),2),(x,134))
    sheet.alpha_composite(scale(sample_frame(s,True),2),(x,270))
text(28,446,'Ảnh dựng theo vị trí và khung native. Nét tròn gốc được biểu diễn lại, không phải ảnh GPU/điện thoại.',12,'#d8c1ac')
sheet.convert('RGB').save(d/'VAC-Bot-Ca-Noi.png',optimize=True)
active=[s for s in samples if s['state']=='SURFACE']
tail=next(s for s in samples if s['state']=='JUMP')
motion=[scale(sample_frame(s,True),4).convert('RGB') for s in [*active,tail]]
# Encoding may combine an identical pair; explicitly account for it so timing is verified.
expected=[]; duration=[]
for i,im in enumerate(motion):
    dt=50 if i<len(active) else 360
    if expected and expected[-1].tobytes()==im.tobytes():
        duration[-1]+=dt
    else:
        expected.append(im);duration.append(dt)
p=d/'VAC-Bot-Ca-Noi-demo.webp'
expected[0].save(p,save_all=True,append_images=expected[1:],duration=duration,lossless=True,loop=0)
opened=Image.open(p); assert opened.n_frames==len(expected)
actual=[]
for i,im in enumerate(expected):
    opened.seek(i);opened.load()
    assert opened.convert('RGB').tobytes()==im.tobytes()
    actual.append(opened.info['duration'])
assert actual==duration
print(f'WebP {opened.n_frames}/{len(expected)} rendered frames decoded exact, {sum(actual)} ms (includes pause).')
