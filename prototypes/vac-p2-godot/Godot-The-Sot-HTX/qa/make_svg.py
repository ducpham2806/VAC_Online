from pathlib import Path
import sys

p=Path(__file__).resolve().parents[1]/"asset"
C={
    "o":"#3D2314", "d":"#4A2C17", "w":"#6E4121", "b":"#A0673A", "e":"#C88A4B",
    "p":"#FFF8EB", "q":"#F3E3C3", "t":"#E0C79A", "f":"#1B3B2B", "s":"#1D5F6E",
    "g":"#FFD166", "l":"#B8F272", "h":"#4E8222", "m":"#6B4A32", "r":"#8D3B24",
    "a":"#A97B4F", "c":"#E6C79C",
}
def draw(full):
    pix=[[" "] * 32 for _ in range(32)]
    def block(x,y,w,h,k):
        for j in range(y,y+h):
            for i in range(x,x+w): pix[j][i]=k
    # Footprint, doubled bamboo handle and tapered woven body.
    block(7,27,19,2,"f"); block(5,28,23,1,"f")
    block(7,15,18,9,"o"); block(8,24,16,3,"o"); block(10,27,12,1,"o")
    block(6,14,20,2,"o"); block(5,15,22,2,"o"); block(6,17,20,2,"o")
    block(8,16,16,2,"d"); block(8,19,16,5,"b"); block(9,24,14,2,"b"); block(11,26,10,1,"w")
    block(7,17,18,1,"c"); block(8,19,16,1,"e"); block(9,21,14,1,"e"); block(10,23,12,1,"e")
    for x in [10,14,18,22]:
        block(x,19,1,5,"w"); block(x+1,21,1,1,"t")
    block(10,11,1,4,"o"); block(11,9,1,3,"o"); block(12,8,7,2,"o"); block(19,9,1,4,"o"); block(20,11,1,4,"o")
    block(12,9,6,1,"e"); block(11,11,1,3,"t"); block(19,11,1,3,"e")
    # A lot of empty space on one silhouette; tightly stacked grain and parcel on the other.
    if full:
        block(9,13,5,3,"g"); block(10,11,3,2,"t"); block(13,12,3,4,"h"); block(15,13,2,3,"l")
        block(17,10,4,5,"o"); block(18,11,4,3,"c"); block(19,10,1,5,"t")
        block(20,14,4,2,"e")
    else:
        block(9,14,5,2,"e"); block(11,13,3,2,"t"); block(15,15,8,1,"w")
    # Paper tag with redundant non-color reading: short dash vs check.
    block(21,18,8,7,"o"); block(21,19,8,7,"o"); block(22,19,6,6,"q"); block(22,19,6,1,"p")
    block(22,24,6,1,"t")
    if full:
        for x,y in [(23,22),(24,23),(25,22),(26,21)]:
            block(x,y,1,1,"f")
    else:
        block(23,22,4,2,"r")
    lines=['<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32" shape-rendering="crispEdges">','<title>Thẻ sọt HTX · '+('Đủ hàng' if full else 'Còn thiếu')+'</title>']
    for y,row in enumerate(pix):
        i=0
        while i<32:
            j=i+1
            while j<32 and row[j]==row[i]: j+=1
            if row[i]!=" ":
                lines.append(f'<rect x="{i}" y="{y}" width="{j-i}" height="1" fill="{C[row[i]]}"/>')
            i=j
    return '\n'.join(lines+['</svg>'])+'\n'
for name,status in [('thieu_hang',False),('du_hang',True)]:
    f=p/f"so_htx_{name}.svg"
    if '--check' in sys.argv: assert f.read_text()==draw(status)
    else: f.write_text(draw(status))
