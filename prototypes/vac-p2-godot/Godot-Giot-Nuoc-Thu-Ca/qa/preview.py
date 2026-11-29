from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont
scene=Path(__file__).resolve().parents[1]
dest=scene.parent
pos=json.loads((scene/'fixtures/positions.json').read_text())
assert pos['frames']==8 and pos['centers']==[[228,186],[513,186]]
fixtures=json.loads((scene/'fixtures/harvest.json').read_text())
receipts=fixtures[0]['receipts']
normal=next(r for r in receipts if r['ok'] and r['occupied'])
final=next(r for r in receipts if r['ok'] and not r['occupied'])
assert normal['tileId']==final['tileId']
atlas=Image.open(scene/'asset/splash-strip.png').convert('RGBA')
fish=Image.open(scene/'fixtures/AQUA_01_1.png').convert('RGBA')
grass=Image.open(scene/'fixtures/tile_grass_xuan.png').convert('RGBA')
nn=Image.Resampling.NEAREST
font=lambda sz,b=False:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',sz)
def tile(phase,keep):
 p=Image.new('RGBA',(178,111),'#1d5f6e')
 p.alpha_composite(grass.resize((178,13),nn),(0,0))
 d=ImageDraw.Draw(p); d.line((8,66,170,66),fill='#2ec4b6',width=2)
 if keep:p.alpha_composite(fish.resize((96,96),nn),(41,5))
 if 0<=phase<8:p.alpha_composite(atlas.crop((18*phase,0,18*(phase+1),12)).resize((72,48),nn),(53,36))
 return p
board=Image.new('RGBA',(900,428),'#211b14'); d=ImageDraw.Draw(board)
text=lambda x,y,t,n,fill='#fff8eb',b=False:d.text((x,y),t,font=font(n,b),fill=fill)
text(24,17,'VAC ONLINE / GIỌT NƯỚC KHI THU CÁ',27,b=True)
text(24,57,'Chỉ phát tại đúng ô sau biên nhận thu thành công · 8 nhịp /14 FPS',17,'#e0c79a')
for i,title in enumerate(['Lứa tiếp theo · cá vẫn còn','Lứa cuối · ô ao trống']):
 y=101+i*143
 text(24,y,title,17,b=True)
 for j,phase in enumerate([-1,2,4,8]):
  x=26+j*214
  board.alpha_composite(tile(phase,i==0 or phase==-1),(x,y+24))
  text(x+4,y+27,('Trước','Nhịp 3','Nhịp 5','Tắt')[j],12,'#fff8eb')
text(24,403,'Ảnh ghép từ PNG gốc, atlas và ca Godot headless; không phải ảnh GPU/thiết bị.',13,'#d1bd9d')
board.convert('RGB').save(dest/'VAC-Giot-Nuoc-Thu-Ca.png')
frames=[]
for i in [-1,*range(8),8]:
 frame=Image.new('RGBA',(448,216),'#211b14'); d=ImageDraw.Draw(frame)
 d.text((14,12),'GIỌT NƯỚC KHI THU CÁ RÔ',font=font(22,True),fill='#fff8eb')
 frame.alpha_composite(tile(i,True),(18,62)); frame.alpha_composite(tile(-1,True),(250,62))
 d.text((18,183),'Ô thu thành công',font=font(14),fill='#e0c79a')
 d.text((250,183),'Ô cạnh không đổi',font=font(14),fill='#e0c79a')
 frames.append(frame.convert('RGB'))
frames[0].save(dest/'VAC-Giot-Nuoc-Thu-Ca.webp',save_all=True,append_images=frames[1:],lossless=True,
 duration=[320]+[71]*8+[425],loop=0)
assert Image.open(dest/'VAC-Giot-Nuoc-Thu-Ca.webp').n_frames==10
