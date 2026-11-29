from pathlib import Path
import sys

p=Path(__file__).resolve().parents[1]/"asset"
color={
    "o":"#3D2314", "d":"#4A2C17", "w":"#6E4121", "b":"#A0673A", "e":"#C88A4B",
    "p":"#FFF8EB", "q":"#F3E3C3", "t":"#E0C79A", "f":"#1B3B2B", "s":"#1D5F6E",
    "n":"#80DEEA", "g":"#FFD166", "y":"#E09F00", "l":"#FFF3B0", "h":"#4E8222",
}
def bake(ready):
    pix=[[" "] * 32 for i in range(32)]
    def box(x,y,w,h,key):
        for row in range(y,y+h):
            for col in range(x,x+w): pix[row][col]=key
    # Shallow wood shadow, miniature shingle supported by one visible peg.
    box(9,28,14,1,"f"); box(12,29,9,1,"f")
    box(13,20,7,9,"o");box(14,21,5,7,"b");box(18,21,1,7,"w")
    box(14,25,3,1,"t");box(14,26,3,1,"e")
    # Three-quarter silhouette and small corner nail registration marks.
    box(7,3,17,1,"o");box(6,4,19,1,"o");box(5,5,22,16,"o")
    box(6,21,20,1,"o");box(7,22,17,1,"o")
    box(6,6,19,15,"b");box(25,6,1,15,"w");box(7,5,17,1,"e")
    box(7,7,17,13,"w");box(8,6,5,1,"t");box(18,6,5,1,"e")
    box(8,19,15,2,"d");box(7,19,2,1,"e");box(22,19,2,1,"e")
    box(9,7,13,13,"d");box(10,8,11,11,"q");box(10,8,11,1,"p")
    box(8,8,1,1,"t");box(22,8,1,1,"t");box(8,18,1,1,"t");box(22,18,1,1,"t")
    # Both glyphs fit 11×10 paper face, different contours without color.
    if ready:
        box(15,9,1,9,"o");box(15,10,1,7,"h")
        for x,y in [(13,10),(12,12),(12,14),(17,10),(18,12),(18,14)]:
            box(x,y,1,2,"o");box(x+1,y,1,1,"g")
        box(14,15,3,1,"l");box(13,16,5,1,"y");box(14,17,3,1,"o")
    else:
        box(12,9,7,1,"s");box(12,17,7,1,"s")
        box(13,10,1,2,"s");box(17,10,1,2,"s")
        box(14,12,3,1,"s");box(15,13,1,1,"s")
        box(14,14,3,1,"s");box(13,15,1,2,"s");box(17,15,1,2,"s")
        box(14,15,3,1,"n");box(15,16,1,1,"n")
    lines=['<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32" shape-rendering="crispEdges">','<title>Thẻ giờ gặt · '+('đến giờ gặt' if ready else 'đang lớn')+'</title>']
    for y,row in enumerate(pix):
        i=0
        while i < 32:
            j=i+1
            while j < 32 and row[j] == row[i]: j+=1
            if row[i]!=' ':
                lines.append(f'<rect x="{i}" y="{y}" width="{j-i}" height="1" fill="{color[row[i]]}"/>')
            i=j
    return '\n'.join(lines+['</svg>'])+'\n'
for name,ready in [('dang_lon',False),('den_gio',True)]:
    f=p/f"the_gio_gat_{name}.svg"
    if '--check' in sys.argv: assert f.read_text()==bake(ready)
    else: f.write_text(bake(ready))
