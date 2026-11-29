from pathlib import Path
import json
from PIL import Image,ImageFont,ImageDraw
base=Path(__file__).resolve().parents[1]
dst=base.parent
p=json.loads((base/'fixtures/positions.json').read_text())
assert p['count']==8 and p['center']==[348,253]
src=lambda name:Image.open(base/name).convert('RGBA')
atlas=src('asset/dust-atlas.png')
grass=src('fixtures/tile_grass_xuan.png')
wells=[src('fixtures/well_0.png'),src('fixtures/well_1.png')]
def scene(repaired,phase):
 c=Image.new('RGBA',(195,179),'#65422e')
 c.alpha_composite(grass.resize((195,50),Image.Resampling.NEAREST),(0,129))
 c.alpha_composite(wells[repaired].resize((128,160),Image.Resampling.NEAREST),(33,0))
 if phase>=0 and phase<p['count']:
  c.alpha_composite(atlas.crop((phase*20,0,(phase+1)*20,14)).resize((80,56),Image.Resampling.NEAREST),(57,91))
 return c
def font(sz,b=False):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',sz)
out=Image.new('RGBA',(934,323),'#2a1c12')
d=ImageDraw.Draw(out)
def text(p,t,s,b=False,ink='#fff8eb'):d.text(p,t,font=font(s,b),fill=ink)
text((24,14),'VAC ONLINE  /  BỤI ĐÁ KHI SỬA GIẾNG',28,True)
text((24,57),'Ảnh ghép từ sprite gốc và atlas 8 khung · 0,5 giây · Chưa gắn trong game',17,ink='#e0c79a')
desc=['Chưa sửa','Biên nhận thành công','Bụi tan dần','Nạp lại không phát']
for i,(a,j) in enumerate([(0,-1),(1,2),(1,5),(1,-1)]):
 x=25+i*226
 text((x,97),desc[i],15,b=True)
 out.alpha_composite(scene(a,j),(x,122))
out.convert('RGB').save(dst/'VAC-Bui-Da-Sua-Gieng.png')
frames=[]
for a,j in [(0,-1),*[(1,j) for j in range(8)],(1,-1)]:
 f=Image.new('RGBA',(310,242),'#2a1c12')
 ImageDraw.Draw(f).text((13,8),'BỤI ĐÁ KHI SỬA GIẾNG',font=font(21,True),fill='#fff8eb')
 f.alpha_composite(scene(a,j),(57,51))
 frames.append(f.convert('RGB'))
frames[0].save(dst/'VAC-Bui-Da-Sua-Gieng.webp',save_all=True,append_images=frames[1:],lossless=True,duration=[380]+[62]*8+[450],loop=0)
assert Image.open(dst/'VAC-Bui-Da-Sua-Gieng.webp').n_frames==10
