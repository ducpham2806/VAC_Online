from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from xml.etree import ElementTree as ET
import json,sys
root=Path(__file__).resolve().parent.parent
entry=json.loads(Path(sys.argv[1]).read_text())
dest=Path(sys.argv[2]); dest.mkdir(parents=True,exist_ok=True)
assert [f['frame'] for f in entry] == list(range(10))
def asset(name):
    return Image.open(root/'pinned'/name).convert('RGBA')
atlas=Image.new('RGBA',(80,8))
atlasdraw=ImageDraw.Draw(atlas)
for rect in ET.parse(root/'asset/giot_tuoi_10x8.svg').iter('{http://www.w3.org/2000/svg}rect'):
    x,y=int(rect.attrib['x']),int(rect.attrib['y'])
    assert rect.attrib['width']==rect.attrib['height']=='1'
    atlasdraw.point((x,y),fill=rect.attrib['fill'])
def frame(f):
    bg=Image.new('RGBA',(64,64))
    grass=asset('tile_grass_xuan.png')
    for x in [0,32]:
        bg.alpha_composite(grass,(x,0))
        bg.alpha_composite(asset('tile_tilled_wet.png' if x==0 else 'tile_tilled_dry.png'),(x,32))
        bg.alpha_composite(asset('CROP_01_1.png'),(x,15))
    fx=f['frame']
    bg.alpha_composite(atlas.crop((fx*8,0,fx*8+8,8)),(21+int(f['x']),52+int(f['y'])))
    return bg
def text(draw,xy,msg,sz=13, color='#fff0db',bold=False):
    font=ImageFont.truetype('DejaVuSans'+('-Bold' if bold else '')+'.ttf',sz)
    draw.text(xy,msg,font=font,fill=color)
imgs=[frame(f) for f in entry]
poster=Image.new('RGBA',(1120,530),'#241911')
dr=ImageDraw.Draw(poster)
text(dr,(27,20),'VAC ONLINE / GIỌT TƯỚI 8 × 8',27,bold=True)
text(dr,(28,58),'01–04 Rơi  ·  05–07 Vỡ giọt  ·  08–10 Tan',17,'#b7e4e9')
text(dr,(28,86),'Ô A nhận tưới mẫu; ô B giữ nguyên và không phát hiệu ứng.',15)
for i,img in enumerate(imgs):
    x=27+(i%5)*215; y=118+(i//5)*180
    dr.rounded_rectangle((x,y,x+204,y+169),radius=10,fill='#463326',outline='#806043',width=2)
    text(dr,(x+12,y+8),f'#{i+1:02d}    {i*1000/12:.0f} ms',12,'#ffe5bd',True)
    poster.alpha_composite(img.resize((128,128), Image.Resampling.NEAREST),(x+38,y+31))
text(dr,(28,491),'Bản chiếu dựng từ khung Godot; không phải ảnh GPU hoặc thiết bị.',12,'#debea9')
poster.convert('RGB').save(dest/'VAC-Giot-Tuoi-Storyboard.png',optimize=True)
idle=frame({'frame':9,'x':0,'y':-3})
idle.alpha_composite(asset('tile_tilled_wet.png'),(0,32))
idle.alpha_composite(asset('CROP_01_1.png').crop((0,17,32,48)),(0,32))
rgb=lambda im: im.resize((320,320),Image.Resampling.NEAREST).convert('RGB')
out=[rgb(im) for im in [*imgs,idle]]
duration=[round((i+1)*1000/12)-round(i*1000/12) for i in range(10)]+[410]
out[0].save(dest/'VAC-Giot-Tuoi-demo.webp',save_all=True,append_images=out[1:],duration=duration,lossless=True,loop=0)
actual=Image.open(dest/'VAC-Giot-Tuoi-demo.webp')
assert actual.n_frames==11
observed=[]
for i,expected in enumerate(out):
    actual.seek(i);actual.load()
    assert actual.convert('RGB').tobytes()==expected.tobytes()
    observed.append(actual.info['duration'])
assert observed==duration
print('PNG storyboard 1120×530. WebP 11 frames decoded exactly, 833 ms action + 410 ms pause. Replay loop is only in the preview file.')
