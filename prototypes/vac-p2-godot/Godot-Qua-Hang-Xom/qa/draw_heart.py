from pathlib import Path
from PIL import Image,ImageDraw

root=Path(__file__).resolve().parents[1]
palette={tuple(map(int,line.split()[:3])) for line in (root/'fixtures/vac_base.gpl').read_text().splitlines() if line.strip() and line.strip()[0].isdigit()}
colors={'o':(61,35,20),'r':(178,58,138),'h':(244,167,185),'s':(255,214,228),'g':(255,243,176)}
assert set(colors.values())<=palette
shape=['.ooo.ooo.','orhhorhho','orhshhhho','orhhhhhro','.orhhhro.','..orrro..','...oro...','....o....']
atlas=Image.new('RGBA',(160,26))
for i,top in enumerate([13,12,10,8,6,4,3,2]):
    frame=Image.new('RGBA',(20,26))
    for y,row in enumerate(shape):
        for x,c in enumerate(row):
            if c!='.':
                if i>=6 and c=='o' and x not in (0,8): continue
                frame.putpixel((5+x,top+y),(*colors[c],255 if i<6 else (150 if i==6 else 96)))
    if 1<=i<=5:
        pen=ImageDraw.Draw(frame)
        for x,y in [(3-i//2,top+5),(16+i//3,top+4),(15,top-1)]:
            pen.point((x,y),fill=(*colors['g'],255))
    atlas.paste(frame,(20*i,0))
atlas.save(root/'asset/gift-heart-atlas.png')
