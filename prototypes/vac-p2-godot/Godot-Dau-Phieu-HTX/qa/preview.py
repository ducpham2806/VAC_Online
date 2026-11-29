from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parents[1]
def tex(f): return Image.open(p/f).convert('RGBA')
crops=[tex('fixtures/CROP_01_3.png'),tex('fixtures/CROP_02_3.png')]
sheet=tex('asset/stamp-atlas.png')
near=Image.Resampling.NEAREST
def font(s,b=False):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',s)
def render(frame):
    im=Image.new('RGBA',(888,386),'#2a180c'); d=ImageDraw.Draw(im)
    d.text((28,25),'VAC ONLINE',font=font(19,True),fill='#e0c79a')
    d.text((28,51),'Dấu đã giao trên phiếu HTX',font=font(35,True),fill='#fff8eb')
    for i,(heading,order,caption,stamped,crop) in enumerate([
        ('Thiếu hàng','Phiếu #1 · Lúa','Chưa có dấu giao',False,0),
        ('Giao thành công','Phiếu #4 · thay chỗ cũ','Đã giao #1',True,0),
        ('Nạp lại','Phiếu #4 · vẫn có trên bảng','Không phát lại dấu',False,0)
    ]):
        x=28+i*280
        d.rounded_rectangle((x,112,x+268,340),radius=10,fill='#4a2c17')
        d.text((x+14,124),heading,font=font(18,True),fill='#fff8eb')
        d.text((x+14,155),order,font=font(13),fill='#f3e3c3')
        im.alpha_composite(crops[crop].resize((104,104),near),(x+82,176))
        if stamped and frame>=0:
            im.alpha_composite(sheet.crop((24*frame,0,24*frame+24,24)).resize((48,48),near),(x+10,282))
            d.text((x+66,298),caption,font=font(16,True),fill='#fff3b0')
        if not stamped:
            d.text((x+14,298),caption,font=font(15),fill='#e0c79a')
    d.text((28,354),'Ảnh ghép minh họa từ PNG bản thử · Phiếu mới không nhận dấu của phiếu cũ',font=font(14),fill='#e0c79a')
    return im.convert('RGB')
render(3).save(p.parent/'VAC-Dau-Phieu-HTX.png')
frames=[render(f) for f in range(8)]+[render(-1)]
frames[0].save(p.parent/'VAC-Dau-Phieu-HTX.webp',save_all=True,append_images=frames[1:],duration=[75]*8+[500],loop=1,lossless=True)
