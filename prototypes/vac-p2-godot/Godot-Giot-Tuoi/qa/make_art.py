from pathlib import Path
import sys
assets=Path(__file__).resolve().parent.parent/'asset'
light='#CDEFF2'; mid='#80DEEA'; fill='#2EC4B6'; shade='#1D5F6E'
colors={'X':light,'o':mid,'+':fill,'s':shade}
# 8x8, each dot is actual transparency; separate frames for falling, impact, dispersal.
rows = [
['........','...X....','..Xo....','..oo....','..+s....','...s....','........','........'],
['........','....X...','...Xo...','...oo...','..o+s...','..++s...','...ss...','........'],
['........','....X...','...Xo...','...oo...','...+o...','..o++s..','..+++s..','...ss...'],
['........','........','....X...','...Xo...','...oo...','..o++s..','..+++s..','...ss...'],
['........','........','........','..X..X..','.o.Xo.o.','..o++s..','.o++++s.','..ssss..'],
['........','........','X......X','.o....o.','...XX...','..o..o..','.o++++o.','..ssss..'],
['........','........','........','o......o','........','..X..X..','.o....o.','..ssss..'],
['........','........','........','........','........','...XX...','o......o','.s....s.'],
['........','........','........','........','........','........','...oo...','.s....s.'],
['........','........','........','........','........','........','........','...oo...'],
]
path=(Path(sys.argv[1]) if len(sys.argv)>1 else assets/'giot_tuoi_10x8.svg')
a=['<svg xmlns="http://www.w3.org/2000/svg" width="80" height="8" viewBox="0 0 80 8" shape-rendering="crispEdges">']
for i,f in enumerate(rows):
    assert len(f)==8 and all(len(line)==8 for line in f)
    a.append(f'  <g id="frame-{i:02d}">')
    for y,line in enumerate(f):
        for x,ch in enumerate(line):
            if ch!='.':
                a.append(f'    <rect x="{8*i+x}" y="{y}" width="1" height="1" fill="{colors[ch]}"/>')
    a.append('  </g>')
a.append('</svg>')
path.write_text('\n'.join(a)+'\n')
