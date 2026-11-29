from pathlib import Path
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parents[1]
palette = {tuple(map(int,p[:3])) for l in (root/'fixtures/vac_base.gpl').read_text().splitlines()
           if (p:=l.split()) and p[0].isdigit()}
transparent=(0,0,0,0)
warm_dark=(61,35,20,255)
wood_edge=(110,65,33,255)
wood_mid=(200,138,75,255)
wood_light=(243,227,195,255)
assert all(c[:3] in palette for c in (warm_dark,wood_edge,wood_mid,wood_light))
count,w,h=9,32,24
atlas=Image.new('RGBA',(w*count,h),transparent)
# Six nonhomogenous arcs radiate out from the point of impact; no RNG.
for f in range(count):
    frame=Image.new('RGBA',(w,h),transparent)
    draw=ImageDraw.Draw(frame)
    for j, (x0,y0,dx,dy,last) in enumerate([
        (12,15,-1.4,-2.8,8),(14,13,-0.5,-3.0,6),(16,13,0.6,-3.6,8),
        (17,15,1.4,-2.9,7),(18,16,1.6,-1.8,5),(13,16,-1.7,-1.7,7),
    ]):
        if f>last: continue
        x=round(x0+dx*f); y=round(y0+dy*f+0.39*f*f)
        if y>21: y=21
        if f>=last-1:
            draw.point((x,y),wood_mid)
        else:
            shape=[(x-1,y),(x,y-1),(x+1,y),(x+2,y+1),(x,y+2),(x-1,y+1)]
            if j%2==0: shape=[(2*x-a,b) for a,b in shape]
            draw.polygon(shape,fill=wood_edge,outline=warm_dark)
            draw.point((x,y),wood_mid)
            if f<5:draw.point((x,y-1),wood_light)
    atlas.paste(frame,(f*w,0))
atlas.save(root/'asset/chips-atlas.png')
