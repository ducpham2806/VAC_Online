from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parents[1]
def load(name):return Image.open(p/name).convert('RGBA')
grass=load('fixtures/tile_grass_xuan.png')
atlas=load('asset/gift-heart-atlas.png')
sprites=[load('fixtures/npc_bacbay_idle_0.png'),load('fixtures/npc_cohuong_idle_0.png')]
nearest=Image.Resampling.NEAREST
def font(size,bold=False):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
states=[('Bác Bảy nhận Lúa','Biên nhận mới · hiện tim',0,True),
        ('Không nhận lần hai','Đã tặng hôm nay · không phát',0,False),
        ('Cô Hương nhận Rau Muống','Biên nhận mới · hiện tim',1,True)]
def poster(f):
    im=Image.new('RGBA',(942,389),'#2a180c'); draw=ImageDraw.Draw(im)
    draw.text((31,22),'VAC ONLINE',font=font(18,True),fill='#e0c79a')
    draw.text((31,50),'Quà hàng xóm',font=font(36,True),fill='#fff8eb')
    for n,(title,sub,npc,accepted) in enumerate(states):
        x=31+n*297
        draw.rounded_rectangle((x,113,x+281,342),radius=12,fill='#4a2c17')
        for row in range(2):
            for col in range(8):
                im.alpha_composite(grass,(x+13+col*32,225+row*32))
        im.alpha_composite(sprites[npc].resize((112,148),nearest),(x+84,143))
        if accepted and f>=0:
            heart=atlas.crop((20*f,0,20*(f+1),26)).resize((40,52),nearest)
            im.alpha_composite(heart,(x+121,115))
        draw.text((x+13,298),title,font=font(17,True),fill='#fff8eb')
        draw.text((x+13,321),sub,font=font(13),fill='#f3e3c3')
    draw.text((31,357),'Ảnh ghép minh họa từ PNG cảnh thử · Không thay sprite, quà hay điểm thân thiết',font=font(14),fill='#e0c79a')
    return im.convert('RGB')
poster(2).save(p.parent/'VAC-Qua-Hang-Xom.png')
frames=[poster(f) for f in range(8)]+[poster(-1)]
frames[0].save(p.parent/'VAC-Qua-Hang-Xom.webp',save_all=True,append_images=frames[1:],duration=[90]*8+[450],loop=1,lossless=True)
