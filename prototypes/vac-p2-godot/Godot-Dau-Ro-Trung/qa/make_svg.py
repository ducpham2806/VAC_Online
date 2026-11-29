from pathlib import Path
import sys

p=Path(__file__).resolve().parents[1]/"asset"
C={
    "o":"#3D2314", "d":"#4A2C17", "w":"#6E4121", "b":"#A0673A", "e":"#C88A4B",
    "p":"#FFF8EB", "q":"#F3E3C3", "t":"#E0C79A", "f":"#1B3B2B", "s":"#1D5F6E",
    "g":"#FFD166", "l":"#B8F272", "h":"#4E8222", "m":"#6B4A32", "r":"#8D3B24",
    "a":"#A97B4F", "c":"#E6C79C",
}
def draw(last):
    pix=[[" "] * 32 for _ in range(32)]
    def block(x,y,w,h,k):
        for j in range(y,y+h):
            for i in range(x,x+w): pix[j][i]=k
    # Wide low nest of rattan and straw, front bevel with warm wood outline.
    block(6,27,20,2,"f"); block(4,28,24,1,"f")
    block(7,18,18,9,"o"); block(5,19,22,5,"o"); block(9,26,14,2,"o")
    block(6,19,20,3,"w"); block(8,22,16,4,"b"); block(10,26,12,1,"w")
    block(8,18,16,1,"b"); block(9,19,14,2,"d")
    for x,y in [(8,20),(10,20),(14,20),(19,20),(22,20),(9,22),(13,22),(17,22),(21,22),(10,24),(14,24),(18,24)]:
        block(x,y,3,1,"e")
    for x,y in [(9,17),(11,18),(14,19),(17,17),(20,18),(22,16),(9,21),(23,21)]:
        block(x,y,2,1,"t")
    def egg(x,y,lit):
        block(x+2,y,4,1,"o")
        block(x+1,y+1,6,2,"o")
        block(x,y+3,8,6,"o")
        block(x+1,y+9,6,1,"o")
        block(x+2,y+1,4,3,"p" if lit else "q")
        block(x+1,y+4,6,4,"q" if lit else "t")
        block(x+2,y+8,4,1,"t" if lit else "e")
        block(x+2,y+4,2,2,"p")
        block(x+5,y+6,2,2,"t")
    if last:
        egg(12,10,True)
        # Small reserved accent tied to last cycle; silhouette remains single egg.
        block(12,22,8,3,"d"); block(13,22,6,1,"e"); block(15,23,2,1,"g")
    else:
        egg(9,8,False)
        egg(16,10,True)
    lines=['<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32" shape-rendering="crispEdges">','<title>Dấu rổ trứng Gà Ri · '+('Lứa cuối' if last else 'Còn nhiều lứa')+'</title>']
    for y,row in enumerate(pix):
        i=0
        while i<32:
            j=i+1
            while j<32 and row[j]==row[i]: j+=1
            if row[i]!=" ":
                lines.append(f'<rect x="{i}" y="{y}" width="{j-i}" height="1" fill="{C[row[i]]}"/>')
            i=j
    return '\n'.join(lines+['</svg>'])+'\n'
for name,status in [('nhieu_lua',False),('lua_cuoi',True)]:
    f=p/f"ro_trung_{name}.svg"
    if '--check' in sys.argv: assert f.read_text()==draw(status)
    else: f.write_text(draw(status))
