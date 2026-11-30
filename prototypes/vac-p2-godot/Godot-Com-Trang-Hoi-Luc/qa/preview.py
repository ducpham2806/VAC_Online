from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parents[1]
atlas=Image.open(p/'asset/stamina-rise.png').convert('RGBA')
bowl=Image.open(p/'fixtures/PROD_01.png').convert('RGBA')
nearest=Image.Resampling.NEAREST
def font(size,b=False):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',size)
def draw(f):
 im=Image.new('RGBA',(984,418),'#2a180c'); canvas=ImageDraw.Draw(im)
 canvas.text((29,23),'VAC ONLINE',font=font(19,True),fill='#e0c79a')
 canvas.text((29,49),'Cơm Trắng hồi đúng phần thiếu',font=font(36,True),fill='#fff8eb')
 for i,(title,caption,score,delta,tail) in enumerate([
  ('Ăn trước nhịp hồi','49 → 50 thể lực','+1',1,'Đã dùng 1 phần cơm'),
  ('Tự hồi tới mức đầy','49 → 50 thể lực','Không phát',0,'Cơm còn nguyên trong kho'),
  ('Còn thiếu thể lực','42 → 47 thể lực','+5',5,'Đã dùng 1 phần cơm')
 ]):
  x=29+314*i
  canvas.rounded_rectangle((x,111,x+299,358),radius=12,fill='#4a2c17')
  canvas.text((x+15,126),title,font=font(20,True),fill='#fff8eb')
  canvas.text((x+15,165),caption,font=font(23,True),fill='#f3e3c3')
  im.alpha_composite(bowl.resize((77,77),nearest),(x+18,215))
  if delta>0 and f>=0:
   im.alpha_composite(atlas.crop((f*24,0,f*24+24,24)).resize((51,51),nearest),(x+108,212))
   canvas.text((x+152,218),score,font=font(29,True),fill='#fff3b0')
  elif not delta:
   canvas.text((x+111,236),score,font=font(18,True),fill='#e0c79a')
  canvas.text((x+15,315),tail,font=font(16),fill='#f3e3c3')
 canvas.text((29,379),'Ảnh ghép minh họa bản thử · Số hiệu ứng lấy từ sổ cái của thao tác dùng cơm',font=font(16),fill='#e0c79a')
 return im.convert('RGB')
draw(3).save(p.parent/'VAC-Com-Trang-Hoi-Luc.png')
frames=[draw(i) for i in range(8)]+[draw(-1)]
frames[0].save(p.parent/'VAC-Com-Trang-Hoi-Luc.webp',save_all=True,append_images=frames[1:],duration=[90]*8+[500],loop=1,lossless=True)
