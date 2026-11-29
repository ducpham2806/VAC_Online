"""Editable source for the original 32px Chapter II objective icons."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parents[1]/"asset"
C={"o":"#3D2314","d":"#4A2C17","w":"#6E4121","b":"#A0673A","e":"#C88A4B","p":"#FFF8EB","q":"#F3E3C3","t":"#E0C79A","f":"#1B3B2B","s":"#1D5F6E","c":"#80DEEA","l":"#B8F272","h":"#4E8222","m":"#6B4A32","a":"#A97B4F"}
def draw(dredge):
    pix=[[" "]*32 for _ in range(32)]
    def block(x,y,w,h,k):
        for j in range(y,y+h):
            for i in range(x,x+w): pix[j][i]=k
    if dredge:
        block(3,24,26,2,"s"); block(5,25,23,2,"s")
        for x,y in [(4,24),(7,26),(21,26),(23,24)]:
            block(x,y,4,1,"c")
        block(7,13,15,10,"o"); block(9,23,11,2,"o")
        block(9,16,11,6,"b"); block(10,21,9,2,"e")
        for x in (11,14,17): block(x,17,1,5,"w")
        block(7,13,15,3,"o"); block(8,14,13,1,"t")
        block(9,13,11,1,"d"); block(11,12,7,2,"m")
        block(8,8,1,5,"o"); block(9,7,1,2,"q")
        block(10,6,7,2,"o"); block(11,7,5,1,"t")
        block(17,7,1,2,"q"); block(18,8,1,4,"o")
        # Separate diagonal handle and silver spade head emerging at the right.
        for k in range(9):
            block(25-k//3,6+k,2,1,"d"); block(24-k//3,6+k,1,1,"e")
        block(22,15,5,4,"o"); block(23,16,3,2,"p"); block(23,18,3,1,"t")
    else:
        block(4,21,24,5,"o"); block(6,26,20,2,"o")
        block(6,22,20,3,"m"); block(7,25,18,2,"b")
        for x,y in [(7,23),(16,24),(8,26),(18,26),(23,22)]:
            block(x,y,4,1,"a")
        block(9,20,14,2,"d"); block(12,19,8,2,"m")
        block(13,13,5,8,"f"); block(15,12,2,8,"h")
        block(8,9,6,3,"f"); block(9,10,5,2,"h"); block(10,10,2,1,"l")
        block(12,12,4,3,"h")
        block(17,8,7,3,"f"); block(18,9,5,2,"h"); block(20,9,2,1,"l")
        block(17,11,4,3,"h")
        for x,y in [(8,17),(21,16),(24,19),(6,19)]:
            block(x,y,2,2,"b"); block(x,y,1,1,"e")
        block(11,22,1,1,"c"); block(22,23,2,1,"c")
    title="Vét bùn đáy ao" if dredge else "Bón bùn phù sa"
    rows=['<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32" shape-rendering="crispEdges">',f'<title>{title}</title>']
    for y,row in enumerate(pix):
        i=0
        while i<32:
            j=i+1
            while j<32 and row[j]==row[i]: j+=1
            if row[i]!=" ": rows.append(f'<rect x="{i}" y="{y}" width="{j-i}" height="1" fill="{C[row[i]]}"/>')
            i=j
    return "\n".join(rows+["</svg>"])+"\n"

for name, is_dredge in [("vet_bun",True),("bon_bun",False)]:
    f=P/f"{name}.svg"
    if '--check' in sys.argv: assert f.read_text()==draw(is_dredge)
    else: f.write_text(draw(is_dredge))
