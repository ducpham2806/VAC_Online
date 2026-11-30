from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parents[1]
atlas=Image.open(p/'asset/hourglass.png').convert('RGBA')
rice=Image.open(p/'fixtures/CROP_01_3.png').convert('RGBA')
nearest=Image.Resampling.NEAREST
def font(size,b=False):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',size)
def draw(f):
 im=Image.new('RGBA',(924,412),'#2a180c'); draw=ImageDraw.Draw(im)
 draw.text((27,23),'VAC ONLINE',font=font(19,True),fill='#e0c79a')
 draw.text((27,50),'Hẹn đơn HTX theo từng ô',font=font(36,True),fill='#fff8eb')
 for i,(title,second,caption) in enumerate([
  ('Trước hạn 1 ms','Còn 00:01','Chưa thể làm mới ô này'),
  ('Đúng mốc','Có thể làm mới','Vẫn chưa có phiếu'),
  ('Sau bấm làm mới','Phiếu #4','Ô kia vẫn đợi hạn riêng')
 ]):
  x=27+294*i
  draw.rounded_rectangle((x,115,x+278,354),radius=12,fill='#4a2c17')
  draw.text((x+14,130),title,font=font(18,True),fill='#fff8eb')
  draw.text((x+14,173),second,font=font(24,True),fill='#fff3b0')
  if i==0:
   img=atlas.crop((20*f,0,20*f+20,22)).resize((60,66),nearest)
   im.alpha_composite(img,(x+15,217))
  elif i==2:
   im.alpha_composite(rice.resize((79,79),nearest),(x+10,214))
  draw.text((x+14,312),caption,font=font(16),fill='#f3e3c3')
 draw.text((27,374),'Ảnh ghép minh họa bản thử · Hai đồng hồ giữ hạn riêng khi nạp lại',font=font(16),fill='#e0c79a')
 return im.convert('RGB')
draw(3).save(p.parent/'VAC-Hen-Don-HTX.png')
frames=[draw(i) for i in range(8)]
frames[0].save(p.parent/'VAC-Hen-Don-HTX.webp',save_all=True,append_images=frames[1:],duration=120,loop=1,lossless=True)
