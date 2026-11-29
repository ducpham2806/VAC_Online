from pathlib import Path
from PIL import Image,ImageDraw
base=Path(__file__).resolve().parents[1]
palette={(int(a),int(b),int(c)) for l in (base/'qa/vac_base.gpl').read_text().splitlines() if (p:=l.split()) and p[0].isdigit() for a,b,c,*_ in [p]}
foam=(205,239,242,255); cyan=(128,222,234,255); deep=(46,139,141,255)
assert all(c[:3] in palette for c in [foam,cyan,deep])
atlas=Image.new('RGBA',(18*8,12),(0,0,0,0))
art=[
[(8,8),(9,7),(10,8)],
[(6,7),(7,6),(9,4),(11,6),(12,7)],
[(4,5),(6,4),(9,2),(12,4),(14,5)],
[(3,6),(5,3),(9,1),(13,3),(15,6)],
[(2,8),(5,6),(9,4),(13,6),(16,8)],
[(3,9),(6,8),(9,7),(12,8),(15,9)],
[(4,9),(7,8),(11,8),(14,9)],
[(5,9),(12,9)],
]
for i, points in enumerate(art):
 d=ImageDraw.Draw(atlas); k=i*18
 for x,y in points:
  d.point((k+x,y),fill=foam if i<5 else cyan)
  if i<5:d.point((k+x,y+1),fill=cyan if y%2 else deep)
 if 2<=i<=5:d.line((k+7,10,k+11,10),fill=deep,width=1)
atlas.save(base/'asset/splash-strip.png')
