import sys
from pathlib import Path

SIZE=32
OUT=Path(__file__).resolve().parents[1]/"asset"
outline="#3D2314"
forest="#1B3B2B"
dark="#4A2C17"
brown="#6E4121"
lim="#A0673A"
amber="#C88A4B"
reed="#E0C79A"
paper="#FFF8EB"
ochre="#F3E3C3"
slate="#1D5F6E"
sky="#80DEEA"
leaf="#4E8222"
light_leaf="#B8F272"
silt="#4E3424"
clay="#6B4A32"
sand="#E6C79C"
green="#2F5F1E"

def make(ready):
    px=[[None]*SIZE for _ in range(SIZE)]
    def rect(x,y,w,h,c):
        for j in range(y,y+h):
            for i in range(x,x+w):
                assert 0 <= i < SIZE and 0 <= j < SIZE
                px[j][i]=c
    # Shallow rake shadow and two silt-colored pebbles at the foot.
    rect(5,28,23,1,forest);rect(7,29,18,1,forest);rect(10,30,14,1,forest)
    rect(5,27,3,1,clay);rect(25,27,4,1,clay);rect(26,26,2,1,sand)
    # Two uprights, right half a pixel/depth lower in the three-quarter view.
    rect(8,16,4,12,outline);rect(9,17,2,10,lim);rect(10,20,1,7,brown)
    rect(21,15,4,13,outline);rect(22,16,2,11,lim);rect(23,17,1,10,brown)
    rect(9,23,2,1,reed);rect(22,23,2,1,reed)
    # Lim board, visible cap grain and a deep brown right edge.
    rect(5,5,22,2,outline);rect(4,7,24,11,outline);rect(5,18,22,1,outline)
    rect(27,8,2,9,outline);rect(27,9,1,7,brown);rect(26,17,1,1,dark)
    rect(6,6,20,2,lim);rect(5,8,21,9,brown);rect(6,17,19,1,lim)
    rect(7,6,7,1,amber);rect(18,6,4,1,amber);rect(24,7,2,1,reed)
    rect(6,8,1,1,reed);rect(24,8,1,1,reed);rect(6,16,1,1,amber);rect(24,16,1,1,amber)
    # Framed giấy dó, pond ripple motif and two-zone status tile.
    rect(8,8,15,8,dark);rect(9,9,13,6,ochre);rect(9,9,12,1,paper)
    rect(16,9,1,6,amber)
    rect(10,11,4,1,slate);rect(11,10,2,1,slate);rect(11,12,4,1,slate)
    rect(10,13,3,1,slate);rect(11,11,2,1,sky)
    rect(17,10,5,5,forest if ready else silt)
    if ready:
        # Pixel checkmark, separate contour and taller than the waiting line.
        rect(21,10,1,1,light_leaf);rect(20,11,2,1,light_leaf)
        rect(17,12,1,1,light_leaf);rect(19,12,2,1,light_leaf)
        rect(17,13,3,1,light_leaf);rect(18,14,2,1,light_leaf)
    else:
        rect(18,12,3,1,paper)
    # Reed tuft on the far edge; restrained so the board wins at 1×.
    rect(26,24,2,3,forest);rect(26,22,1,3,leaf);rect(28,23,1,3,forest)
    rect(28,22,1,2,green);rect(29,24,1,2,forest);rect(27,24,1,2,light_leaf)
    # Export a one-unit-high span for each contiguous same-color run.
    result=['<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32" shape-rendering="crispEdges">',
            '  <title>Bảng bờ ao VAC — '+('đủ' if ready else 'chờ')+'</title>']
    for y,row in enumerate(px):
        x=0
        while x<SIZE:
            c=row[x]; k=x+1
            while k<SIZE and row[k]==c: k+=1
            if c is not None:
                result.append(f'  <rect x="{x}" y="{y}" width="{k-x}" height="1" fill="{c}"/>')
            x=k
    result.append('</svg>')
    return '\n'.join(result)+'\n'

if __name__=="__main__":
    for name,state in (("cho",False),("du",True)):
        out=OUT/f"bang_bo_ao_{name}.svg"
        src=make(state)
        if "--check" in sys.argv:
            assert out.read_text()==src, out
        else:
            out.write_text(src)
