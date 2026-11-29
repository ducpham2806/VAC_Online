from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
native=Path(__file__).resolve().parents[1]
out=native.parent
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
tree=Image.open(native/'fixtures/xoan_0.png').convert('RGBA')
grass=Image.open(native/'fixtures/tile_grass_xuan.png').convert('RGBA')
atlas=Image.open(native/'asset/chips-atlas.png').convert('RGBA')
res=Image.Resampling.NEAREST
def card(row):
    art=Image.new("RGBA",(920,410), "#2a180c")
    d=ImageDraw.Draw(art)
    d.text((32,24),"VAC ONLINE",font=ImageFont.truetype(bold,20),fill='#e0c79a')
    d.text((32,55),"Mảnh gỗ khi dọn gốc cây",font=ImageFont.truetype(bold,34),fill='#fff8eb')
    for j,(state,label) in enumerate(row):
        x=32+j*294
        d.rounded_rectangle((x,112,x+267,350),radius=12,fill='#4a2c17')
        for y in range(2):
            for n in range(4):
                art.alpha_composite(grass.resize((60,48),res),(x+14+n*60,209+y*48))
        if state=="tree":
            art.alpha_composite(tree.resize((168,196),res),(x+48,114))
        elif isinstance(state,int):
            chip=atlas.crop((state*32,0,(state+1)*32,24)).resize((160,120),res)
            art.alpha_composite(chip,(x+54,229))
        d.text((x+14,318),label,font=ImageFont.truetype(bold,17),fill="#fff8eb")
    d.text((32,372),"Ảnh ghép từ PNG thử nghiệm · Không thay đổi cây gốc hay luật chơi",font=ImageFont.truetype(font,17),fill='#e0c79a')
    return art.convert("RGB")
state=lambda f:[("tree","Thiếu năng lượng"),(f,"Dọn thành công"),("saved","Nạp bản lưu")]
card(state(3)).save(out/'VAC-Manh-Go-Don-Goc-Cay.png')
frames=[card(state("tree"))]+[card(state(f)) for f in range(9)]+[card(state("saved"))]
frames[0].save(out/'VAC-Manh-Go-Don-Goc-Cay.webp',save_all=True,append_images=frames[1:],
               duration=[620]+[60]*9+[620],loop=0,lossless=True)
