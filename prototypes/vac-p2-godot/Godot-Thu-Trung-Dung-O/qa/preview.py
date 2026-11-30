from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parents[1]
def tex(name):return Image.open(p/name).convert('RGBA')
sheet=tex('asset/egg-pickup.png')
coop=tex('fixtures/coop_1.png'); hen=tex('fixtures/ANI_01_0.png')
near=Image.Resampling.NEAREST
def font(size,b=False):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',size)
def draw(f):
 im=Image.new('RGBA',(942,420),'#2a180c'); d=ImageDraw.Draw(im)
 d.text((29,23),'VAC ONLINE',font=font(19,True),fill='#e0c79a')
 d.text((29,50),'Thu trứng đúng ô',font=font(37,True),fill='#fff8eb')
 for i,(title,badge,caption,kept) in enumerate([
  ('Vừa tới lứa','Có thể thu','Chưa ghi trứng vào kho',True),
  ('Thu lứa đầu','+1 trứng','Gà còn ở ô này',True),
  ('Thu lứa cuối','+1 trứng','Ô này trống, ô bên cạnh giữ nguyên',False)
 ]):
  x=29+298*i
  d.rounded_rectangle((x,113,x+283,360),radius=12,fill='#4a2c17')
  d.text((x+15,128),title,font=font(20,True),fill='#fff8eb')
  im.alpha_composite(coop.resize((116,116),near),(x+14,163))
  if kept: im.alpha_composite(hen.resize((58,58),near),(x+39,205))
  if i>0 and f>=0:
   im.alpha_composite(sheet.crop((f*24,0,(f+1)*24,24)).resize((50,50),near),(x+163,188))
  d.text((x+15,290),badge,font=font(22,True),fill='#fff3b0')
  d.text((x+15,327),caption,font=font(13),fill='#f3e3c3')
 d.text((29,380),'Ảnh ghép minh họa bản thử · Chỉ biên nhận thu thành công mới phát hiệu ứng',font=font(16),fill='#e0c79a')
 return im.convert('RGB')
draw(3).save(p.parent/'VAC-Thu-Trung-Dung-O.png')
frames=[draw(f) for f in range(8)]+[draw(-1)]
frames[0].save(p.parent/'VAC-Thu-Trung-Dung-O.webp',save_all=True,append_images=frames[1:],duration=[90]*8+[500],loop=1,lossless=True)
