from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
p=Path(__file__).resolve().parents[1]
f=p/"fixtures"
atlas=Image.open(f/"sale-spark.png").convert("RGBA")
im=Image.new("RGBA",(720,320),"#2a1c14")
dr=ImageDraw.Draw(im)
font=lambda n: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",n)
dr.text((27,22),"VAC Online · Biên nhận bán nhanh",font=font(29),fill="#f5dab0")
dr.text((28,67),"Bản đối chiếu raster cục bộ · không phải ảnh chụp Godot",font=font(15),fill="#e3bf96")
for (x,name,src,total) in [(28,"Lúa","CROP_01.png","+8 vàng"),(374,"Rau Muống","CROP_02.png","+6 vàng")]:
 dr.rounded_rectangle((x,111,x+318,207),radius=7,fill="#593823",outline="#a8794c",width=2)
 icon=Image.open(f/src).convert("RGBA").resize((56,56),Image.Resampling.NEAREST)
 im.alpha_composite(icon,(x+14,131))
 dr.text((x+86,124),name,font=font(22),fill="#f5dab0")
 dr.text((x+86,158),total,font=font(17),fill="#ffe27d")
 im.alpha_composite(atlas.crop((96,0,128,32)).resize((48,48),Image.Resampling.NEAREST),(x+241,136))
dr.text((28,222),"Tám khung phản hồi · khung 4 dùng khi giảm chuyển động",font=font(15),fill="#f5dab0")
for i in range(8):
 x=28+i*72
 dr.rectangle((x,254,x+48,301),fill="#412b1e",outline="#a8794c")
 im.alpha_composite(atlas.crop((i*32,0,(i+1)*32,32)),(x+8,262))
im.convert("RGB").save(p.parent/"VAC-Bien-Nhan-Ban-Nhanh.png",optimize=True)
