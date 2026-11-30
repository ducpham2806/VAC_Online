from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parents[1]
npc=Image.open(p/'fixtures/npc_bacbay_idle_0.png').convert('RGBA')
scroll=Image.open(p/'asset/story-scroll.png').convert('RGBA')
near=Image.Resampling.NEAREST
def font(s,b=False):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',s)
def render(frame):
 im=Image.new('RGBA',(938,419),'#2a180c'); d=ImageDraw.Draw(im)
 d.text((28,21),'VAC ONLINE',font=font(18,True),fill='#e0c79a')
 d.text((28,48),'Cùng 2 tim, khác lượt mở chuyện',font=font(35,True),fill='#fff8eb')
 for i,(title,rule,sub1,sub2) in enumerate([
   ('Tặng trước, nói sau','130 → 210 → 230 điểm','Mở cảnh ở lời trò chuyện đầu ngày','Quà chỉ đưa qua ngưỡng.'),
   ('Nói trước, tặng sau','130 → 150 → 230 điểm','Đủ tim, đợi lượt trò chuyện ngày sau','Nạp lại không tự mở cảnh.')]):
  x=28+i*448
  d.rounded_rectangle((x,112,x+433,357),radius=12,fill='#4a2c17')
  d.text((x+18,126),title,font=font(23,True),fill='#fff8eb')
  d.text((x+18,165),rule,font=font(20),fill='#f3e3c3')
  im.alpha_composite(npc,(x+336,208))
  if i==0 and frame>=0:
   im.alpha_composite(scroll.crop((24*frame,0,24*frame+24,24)).resize((56,56),near),(x+17,202))
  if i==1:
   d.rounded_rectangle((x+18,213,x+157,246),radius=6,fill='#6e4121')
   d.text((x+30,218),'ĐÃ ĐỦ 2 TIM',font=font(16,True),fill='#fff3b0')
  d.text((x+18,292),sub1,font=font(18,True),fill='#fff8eb')
  d.text((x+18,323),sub2,font=font(16),fill='#e0c79a')
 d.text((28,380),'Ảnh ghép minh họa bản thử từ raster · Bác Bảy và Cô Hương cùng theo quy tắc này',font=font(16),fill='#e0c79a')
 return im.convert('RGB')
render(3).save(p.parent/'VAC-Chuyen-Hai-Tim.png')
frames=[render(i) for i in range(8)]+[render(-1)]
frames[0].save(p.parent/'VAC-Chuyen-Hai-Tim.webp',save_all=True,append_images=frames[1:],duration=[90]*8+[500],loop=1,lossless=True)
