from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parents[1]
atlas=Image.open(p/'asset/seed-warning.png').convert('RGBA')
plants=[Image.open(p/f'fixtures/CROP_{i}.png').convert('RGBA') for i in ('03_3','03_3','01_0')]
near=Image.Resampling.NEAREST
def font(size,b=False):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',size)
def render(f):
 im=Image.new('RGBA',(954,413),'#2a180c'); ink=ImageDraw.Draw(im)
 ink.text((29,22),'VAC ONLINE',font=font(19,True),fill='#e0c79a')
 ink.text((29,50),'Giống hết mùa, chọn lại rõ ràng',font=font(36,True),fill='#fff8eb')
 for i,(title,name,caption) in enumerate([
   ('Vừa sang Hạ','Ngô Nếp đã chọn','Không tự đổi sang giống khác'),
   ('Thử gieo Ngô','Hết mùa','Ô trống · không trừ vàng'),
   ('Chọn rồi gieo Lúa','Đã gieo cùng ô','Chỉ trừ 2 vàng khi gieo thật')]):
  x=29+i*303
  ink.rounded_rectangle((x,115,x+287,357),radius=12,fill='#4a2c17')
  ink.text((x+15,130),title,font=font(20,True),fill='#fff8eb')
  ink.text((x+15,173),name,font=font(22,True),fill='#fff3b0')
  im.alpha_composite(plants[i].resize((83,83),near),(x+24,212))
  if i==1 and f>=0:
   img=atlas.crop((f*24,0,(f+1)*24,24)).resize((61,61),near)
   im.alpha_composite(img,(x+120,220))
  ink.text((x+15,316),caption,font=font(16),fill='#f3e3c3')
 ink.text((29,377),'Ảnh ghép minh họa bản thử · Hành Lá & Rau Mùi cũng theo quy tắc này',font=font(16),fill='#e0c79a')
 return im.convert('RGB')
render(3).save(p.parent/'VAC-Giong-Het-Mua.png')
frames=[render(i) for i in range(8)]+[render(-1)]
frames[0].save(p.parent/'VAC-Giong-Het-Mua.webp',save_all=True,append_images=frames[1:],duration=[90]*8+[500],loop=1,lossless=True)
