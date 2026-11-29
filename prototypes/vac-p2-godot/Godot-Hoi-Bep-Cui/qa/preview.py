from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
p=Path(__file__).resolve().parents[1]
src=Image.open(p/'fixtures/kitchen_1.png').convert("RGBA")
grass=Image.open(p/'fixtures/tile_grass_xuan.png').convert("RGBA")
atlas=Image.open(p/'asset/steam-atlas.png').convert("RGBA")
nearest=Image.Resampling.NEAREST
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def draw(frame):
    im=Image.new("RGBA",(920,414),"#2a180c"); d=ImageDraw.Draw(im)
    d.text((32,23),"VAC ONLINE",font=ImageFont.truetype(bold,20),fill='#e0c79a')
    d.text((32,54),"Hơi bếp theo giờ nấu",font=ImageFont.truetype(bold,36),fill='#fff8eb')
    for j,(title,sub) in enumerate([
        ('Bếp nghỉ','Thiếu nguyên liệu hoặc chưa biết món'),
        ('Đang nấu','Hơi bay dưới mái bếp'),
        ('Nấu xong','Hơi tắt · có thể nhận món'),
    ]):
        x=32+j*294
        d.rounded_rectangle((x,114,x+267,361),radius=12,fill='#4a2c17')
        for y in range(2):
            for k in range(4):
                im.alpha_composite(grass.resize((60,48),nearest),(x+14+k*60,216+y*48))
        im.alpha_composite(src.resize((192,192),nearest),(x+38,122))
        if j==1 and frame>=0:
            sprite=atlas.crop((24*frame,0,24*(frame+1),28)).resize((72,84),nearest)
            im.alpha_composite(sprite,(x+67,166))
        d.text((x+14,318),title,font=ImageFont.truetype(bold,18),fill='#fff8eb')
        d.text((x+14,342),sub,font=ImageFont.truetype(font,12),fill='#e0c79a')
    d.text((32,379),"Ảnh ghép từ PNG thử nghiệm · Không thay hình Bếp Củi hay thời gian nấu",font=ImageFont.truetype(font,16),fill='#e0c79a')
    return im.convert("RGB")
draw(2).save(p.parent/'VAC-Hoi-Bep-Cui.png')
frames=[draw(f) for f in range(8)]
frames[0].save(p.parent/'VAC-Hoi-Bep-Cui.webp',save_all=True,append_images=frames[1:],duration=95,loop=0,lossless=True)
