from pathlib import Path
import sys

p=Path(__file__).resolve().parents[1]/"asset"
C={
    "o":"#3D2314", "d":"#4A2C17", "w":"#6E4121", "b":"#A0673A", "e":"#C88A4B",
    "p":"#FFF8EB", "q":"#F3E3C3", "t":"#E0C79A", "f":"#1B3B2B", "s":"#1D5F6E",
    "g":"#FFD166", "l":"#B8F272", "h":"#4E8222", "m":"#6B4A32", "r":"#8D3B24",
    "a":"#A97B4F", "c":"#E6C79C",
}
def draw(opened):
    pix=[[" "] * 32 for _ in range(32)]
    def block(x,y,w,h,k):
        for j in range(y,y+h):
            for i in range(x,x+w): pix[j][i]=k
    # Ground plaque, tied wooden stake, and roof in local 3/4 perspective.
    block(5,27,23,2,"f"); block(8,29,18,1,"f")
    block(7,26,19,2,"m"); block(8,26,12,1,"a"); block(20,25,4,1,"c")
    block(11,6,3,22,"o"); block(12,7,1,19,"e")
    block(10,21,4,2,"t"); block(10,23,4,1,"w")
    block(13,7,13,1,"o"); block(13,8,14,13,"o"); block(13,21,13,1,"o")
    block(14,8,11,1,"e"); block(14,9,12,11,"w"); block(14,20,11,1,"b")
    block(15,9,9,10,"q"); block(15,9,9,1,"p")
    block(25,10,1,9,"d"); block(15,19,9,1,"d")
    block(14,11,1,1,"t"); block(24,11,1,1,"t")
    if opened:
        # The three strips and a shoot are distinct from the thorn X.
        for y in [13,15,17]:
            block(16,y,7,1,"m"); block(17,y,4,1,"e"); block(22,y,1,1,"o")
        block(19,11,1,4,"f"); block(17,11,2,1,"l"); block(20,10,2,1,"h")
        block(20,11,1,1,"h"); block(18,12,1,1,"h")
    else:
        for k in range(7):
            block(16+k,11+k,1,1,"o")
            block(22-k,11+k,1,1,"r")
        block(16,12,2,1,"m"); block(21,16,2,1,"m")
        block(18,15,3,1,"d")
    lines=['<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32" shape-rendering="crispEdges">','<title>Mốc đất · '+('Ruộng đã mở' if opened else 'Đất hoang')+'</title>']
    for y,row in enumerate(pix):
        i=0
        while i<32:
            j=i+1
            while j<32 and row[j]==row[i]: j+=1
            if row[i]!=" ":
                lines.append(f'<rect x="{i}" y="{y}" width="{j-i}" height="1" fill="{C[row[i]]}"/>')
            i=j
    return '\n'.join(lines+['</svg>'])+'\n'
for name,status in [('dat_hoang',False),('ruong_mo',True)]:
    f=p/f"moc_dat_{name}.svg"
    if '--check' in sys.argv: assert f.read_text()==draw(status)
    else: f.write_text(draw(status))
