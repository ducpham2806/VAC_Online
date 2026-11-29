from pathlib import Path
from PIL import Image
import sys
base=Path(sys.argv[1]); kind=sys.argv[2]
if kind=='stock-frame':
    f=base/'Preview.gd'
    orig=f.read_text()
    needle='frames.append(load("res://%s/%s_%d.png" % [folder, IDS[i], stage_idx]))'
    replacement= 'frames.append(load("res://generated/CROP_02_3.png" if IDS[i] == "CROP_06" and stage_idx == 3 else "res://%s/%s_%d.png" % [folder, IDS[i], stage_idx]))'
    assert orig.count(needle)==1
    f.write_text(orig.replace(needle,replacement))
elif kind=='lost-cue':
    f=base/'draft/CROP_06_3.png'
    im=Image.open(f).convert('RGBA')
    pixels=list(im.get_flattened_data())
    assert pixels.count((178,58,138,255))==47
    im.putdata([(61,35,20,255) if rgba==(178,58,138,255) else rgba for rgba in pixels])
    im.save(f)
else:
    raise ValueError(kind)
