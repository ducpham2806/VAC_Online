from pathlib import Path
from PIL import Image,ImageDraw
base=Path(__file__).resolve().parents[1]
palette={(int(a),int(b),int(c)) for l in (base/'fixtures/vac_base.gpl').read_text().splitlines() if (p:=l.split()) and p[0].isdigit() for a,b,c,*_ in [p]}
core=(224,199,154,255); dust=(169,123,79,255); edge=(243,227,195,255)
assert all(c[:3] in palette for c in [core,dust,edge])
atlas=Image.new("RGBA",(20*8,14))
dims=[[(8,11),(10,10),(12,11)],[(7,10),(10,8),(13,10)],[(5,8),(9,6),(14,9)],[(3,6),(8,4),(16,7)],[(2,6),(8,3),(18,8)],[(1,7),(6,4),(18,9)],[(1,9),(5,6),(17,10)],[(4,7),(17,10)]]
d=ImageDraw.Draw(atlas)
for i,cells in enumerate(dims):
 for j,(x,y) in enumerate(cells):
  x+=i*20
  d.point((x,y),fill=edge if j==1 else core)
  if i in range(1,6):d.point((x+1,y),fill=dust)
  if i in range(1,4):d.point((x,y+1),fill=core)
atlas.save(base/'asset/dust-atlas.png')
