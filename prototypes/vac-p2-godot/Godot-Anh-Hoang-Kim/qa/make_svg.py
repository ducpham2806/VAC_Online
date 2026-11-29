"""Original 32px hand-configured geometry, single soft bloom (non-strobing)."""
from pathlib import Path
import sys

P=Path(__file__).resolve().parents[1]/"asset"
C={"d":"#6B4A32","a":"#A97B4F","b":"#FFB703","g":"#FFD166","p":"#FFF8EB","q":"#F3E3C3","o":"#3D2314"}
KEY=[
    ([(15,10,3),(21,17,2)],[(8,17),(24,12),(18,21)],"a"),
    ([(15,9,5),(23,15,3),(8,16,3)],[(9,8),(22,7),(27,10),(5,13),(22,23),(12,22)],"g"),
    ([(15,8,4),(25,13,2),(7,13,2)],[(10,6),(21,6),(27,14),(19,19),(9,20)],"b"),
    ([(17,7,2)],[(11,8),(23,8),(25,13),(12,17),(20,18)],"a"),
]

def svg(frame):
    pix=[[" "]*32 for _ in range(32)]
    def pt(x,y,k): pix[y][x]=k
    def star(x,y,r):
        for k in range(-r,r+1):
            tone= "b" if abs(k)==r else "g"
            pt(x+k,y,tone); pt(x,y+k,tone)
        for k in [-1,1]:
            pt(x+k,y-1,"q"); pt(x+k,y+1,"q")
        pt(x,y,"p")
        if r>=4:
            for ax,ay in [(2,2),(-2,2),(2,-2),(-2,-2)]:
                pt(x+ax,y+ay,"b")
    stars, motes, faint=KEY[frame-1]
    for x,y in motes: pt(x,y,faint)
    for x,y,r in stars: star(x,y,r)
    rows=['<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32" shape-rendering="crispEdges">',f'<title>Ánh Hoàng Kim · hình {frame}</title>']
    for y,row in enumerate(pix):
        i=0
        while i<32:
            j=i+1
            while j<32 and row[j]==row[i]: j+=1
            if row[i]!=" ": rows.append(f'<rect x="{i}" y="{y}" width="{j-i}" height="1" fill="{C[row[i]]}"/>')
            i=j
    return "\n".join(rows+["</svg>"])+"\n"

for idx in range(1,5):
    f=P/f"anh_hoang_kim_0{idx}.svg"
    if '--check' in sys.argv: assert f.read_text()==svg(idx)
    else: f.write_text(svg(idx))
