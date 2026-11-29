"""Build a Vietnamese evidence card from Godot-decoded icons and the exact engine JSON."""
import json,re,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
src,out,palette,fixture=map(Path,sys.argv[1:5])
colors={tuple(map(int,m.groups())) for m in re.finditer(r'^\s*(\d+)\s+(\d+)\s+(\d+)\s+#',palette.read_text(),re.M)}
assert len(colors)==64
art=[Image.open(src/f'{k}.png').convert('RGBA') for k in ('vet_bun','bon_bun')]
for name,im in zip(('Vét','Bón'),art):
    px=im.get_flattened_data() if hasattr(im,'get_flattened_data') else im.getdata()
    used={x[:3] for x in px if x[3]}
    assert im.size==(32,32) and {x[3] for x in px}=={0,255} and used<=colors and (61,35,20) in used
    print(f'{name}: 32×32 binary alpha; {len(used)} approved colors; warm outline')
assert art[0].getchannel("A").tobytes()!=art[1].getchannel("A").tobytes()
S=Image.new("RGB",(1100,690),'#202c22'); d=ImageDraw.Draw(S)
FD=Path("/usr/share/fonts/truetype/dejavu")
def tx(x,y,msg,n,ink="#fff8eb",bold=False,serif=False):
    nm=("DejaVuSerif" if serif else "DejaVuSans")+("-Bold" if bold else "")+".ttf"
    d.text((x,y),msg,font=ImageFont.truetype(str(FD/nm),n),fill=ink)
d.rectangle((42,31,72,36),fill="#FFD166")
tx(87,24,"VAC ONLINE  /  ĐIỀN TRANG ĐỢT 1",14,"#E0C79A",True)
tx(41,53,"Sổ Gia Phả II",54,bold=True,serif=True)
tx(44,126,"MÙI KHÓI BẾP CỦA MẸ & BÍ MẬT ĐÁY AO",17,"#E0C79A",True)
for i,(title,desc) in enumerate([("Vét bùn đáy ao","Xô bùn và xẻng bên mép nước"),("Bón bùn phù sa","Mầm xanh trên lớp bùn sẫm")]):
    x=43+i*513
    d.rounded_rectangle((x,170,x+488,311),14,fill="#322B22",outline="#6e4121",width=2)
    f=art[i].resize((96,96),Image.Resampling.NEAREST)
    S.paste(f,(x+22,189),f)
    tx(x+145,205,title,26,"#fff8eb",True)
    tx(x+145,249,desc,16,"#e0c79a")
data=json.loads(fixture.read_text())
assert data["live"] is False
blocks=[("Trước khi vét",data["ordinary"]["before"]),("Đã vét",data["ordinary"]["dredged"]),
        ("Bón thường",data["ordinary"]["applied"]),("Bón ra Hoàng Kim",data["golden"]["applied"])]
for i,(title,values) in enumerate(blocks):
    x=43+(i%2)*513;y=341+(i//2)*129
    done=all(v['done'] for v in values)
    d.rounded_rectangle((x,y,x+488,y+110),11,fill="#2c392a",outline="#4a583e",width=2)
    tx(x+20,y+11,title,23,bold=True)
    a,c=values
    tx(x+20,y+46,f"Vét {a['have']}/{a['target']}   ·   Bón {c['have']}/{c['target']}",20,"#f3e3c3")
    tx(x+20,y+78,"ĐỦ HAI MỤC TIÊU" if done else "CHƯA ĐỦ",13,"#B8F272" if done else "#FFD166",True)
d.line((43,620,1050,620),fill="#6e4121",width=2)
tx(43,639,"Cảnh minh họa · Đủ mục tiêu không mở Chương 2 và không nhận thưởng.",16,"#E0C79A")
S.save(out)
