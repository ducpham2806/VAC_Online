from pathlib import Path
import json, sys
from PIL import Image, ImageDraw, ImageFont
src = Path(__file__).resolve().parent.parent
data = json.loads(Path(sys.argv[1]).read_text())
dst = Path(sys.argv[2])
phases = ["Mầm", "Cây con", "Lên tán", "Chín"]
opts = {(d['stage'],d['wet']):d['crops'] for d in data}
assert len(opts)==8
def label(draw, xy, s, size, col='#fff4da', anchor=None, bold=False):
    family='DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'
    draw.text(xy,s,font=ImageFont.truetype(family,size),fill=col,anchor=anchor)
def asset(path):
    return Image.open(src / path.replace('res://','')).convert('RGBA')
def plot(stage,wet):
    art=Image.new('RGBA',(96,64))
    for col,crop in enumerate(opts[stage,wet]):
        x=col*32
        art.alpha_composite(asset('generated/tile_grass_xuan.png'),(x,0))
        art.alpha_composite(asset('generated/tile_tilled_'+('wet' if wet else 'dry')+'.png'),(x,32))
        texture=asset(crop['path'])
        # Stock plot.Sprite2D top-left: center + (0,15) + (-16,-48).
        assert texture.getchannel('A').getbbox()==(crop['used'][0],crop['used'][1],crop['used'][0]+crop['used'][2],crop['used'][1]+crop['used'][3])
        art.alpha_composite(texture,(x,15))
    return art
for wet in [True,False]:
    dims=(1280,720) if wet else (844,390)
    im=Image.new('RGBA', dims,'#211a14')
    dr=ImageDraw.Draw(im)
    title_y=26 if wet else 15
    label(dr,(32 if wet else 18,title_y),'VAC / ĐỐI CHIẾU NGOÀI RUỘNG',32 if wet else 22,bold=True)
    label(dr,(32 if wet else 18,70 if wet else 48),'Khoai Lang Mật bản nháp · chính giữa mỗi ô so sánh',19 if wet else 13,'#ebc188')
    label(dr,(32 if wet else 18,102 if wet else 70), 'Luống ướt • 4 giai đoạn, không đổi dữ liệu game' if wet else 'Luống khô • 4 giai đoạn, không đổi dữ liệu game',16 if wet else 11,'#e7d9c1')
    for stage in range(4):
        pitch_x,pitch_y=(596,280) if wet else (399,135)
        card_x=(32 if wet else 18)+(stage%2)*pitch_x
        card_y=(141 if wet else 97)+(stage//2)*pitch_y
        card_w,card_h=(566,255) if wet else (391,123)
        dr.rounded_rectangle((card_x,card_y,card_x+card_w,card_y+card_h),radius=13 if wet else 8,fill='#392d22',outline='#725740',width=2)
        label(dr,(card_x+(14 if wet else 10),card_y+(10 if wet else 5)),f'{stage+1:02}   {phases[stage]}',19 if wet else 13,bold=True)
        scale=3 if wet else 1
        strip=plot(stage,wet).resize((96*scale,64*scale),Image.Resampling.NEAREST)
        px=card_x+(card_w-strip.width)//2
        py=card_y+(34 if wet else 28)
        im.alpha_composite(strip,(px,py))
        # compact variant labels on the card, not inside native crop cells
        if wet:
            for c,name in enumerate(('Lúa','Khoai Lang Mật • NHÁP','Rau Muống')):
                label(dr,(px+(16+c*32)*scale,py+strip.height+12),name,10,'#ffe3a5' if c==1 else '#ead8bc','mt')
        else:
            label(dr,(card_x+card_w//2,py+strip.height+10),'Lúa   /   KHOAI NHÁP   /   Rau Muống',10,'#ffe3a5','mt')
    label(dr,(32 if wet else 18,704 if wet else 378),'Ảnh ghép theo dữ liệu Godot; không phải ảnh màn hình trên thiết bị.',13 if wet else 10,'#cfbca9','ls')
    im.convert('RGB').save(dst/('VAC-Khoai-Field-Uot.png' if wet else 'VAC-Khoai-Field-Kho.png'),optimize=True)
