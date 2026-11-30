"""Reproduce this isolated draft, never an atlas or an in-game replacement."""
from pathlib import Path
import hashlib
import sys
from PIL import Image
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/"tools/art"))
from import_sheet import import_sheet, save_all
from recolor_outline import load_gpl
palette=load_gpl(str(ROOT/"art/palette/vac_base.gpl"))
src=ROOT/"source/CROP_N01_sheet_draft.png"
frames=import_sheet(str(src),"strip:4",(48,48),palette,fit=(28,44))
dest=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"Godot-CROP-N01/frames"
assert len(palette)==64 and len(frames)==4
assert not save_all({f"CROP_N01_{i}":im for i,im in enumerate(frames)},str(dest),palette)
area=[]
purples=[]
for i,im in enumerate(frames):
    rgba=im.convert("RGBA")
    pixels=rgba.get_flattened_data()
    colors={p[:3] for p in pixels if p[3]}
    a=sum(p[3]==255 for p in pixels)
    lilac=sum(p[3]==255 and p[0]>p[1]+16 and p[2]>p[1]+16 for p in pixels)
    b=rgba.getbbox()
    assert rgba.size==(48,48)
    assert colors<=set(palette) and (0,0,0) not in colors and (255,0,255) not in colors
    assert {p[3] for p in pixels}=={0,255}
    assert 0<b[0]<b[2]<48 and b[2]-b[0]<=30 and b[3]==48
    assert abs((b[0]+b[2])/2-24)<=1.5
    area.append(a);purples.append(lilac)
    print(f"Stage {i}: occupied={a}; bottom-aligned bounds={b}; palette={len(colors)}/64; bulb-tone pixels={lilac}; file={hashlib.sha256((dest/f'CROP_N01_{i}.png').read_bytes()).hexdigest()}")
assert area==sorted(set(area))
assert purples[3]>=5 and purples[3]>max(purples[:3])
sheet=Image.new("RGBA",(192,48))
for i,a in enumerate(frames):
    sheet.alpha_composite(a,(i*48,0))
sheet.save(dest/"CROP_N01_strip_4x48.png")
