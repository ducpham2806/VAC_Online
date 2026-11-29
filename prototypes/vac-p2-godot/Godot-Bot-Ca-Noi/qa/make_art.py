from pathlib import Path
import sys
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent.parent/'asset/bot_ca_noi.svg'
# Global anchor at the fish's surface point. Each foam cluster remains under/aside fish.
cells=[
[(2,6,1),(3,6,1),(7,6,0),(8,6,1)],
[(1,5,1),(2,5,0),(3,6,2),(8,4,0),(7,5,1),(9,5,1),(8,6,2)],
[(0,4,0),(1,4,1),(2,5,1),(1,6,2),(8,2,0),(7,3,1),(9,3,1),(8,4,2),(10,5,1)],
[(0,3,1),(1,2,0),(2,3,1),(1,4,2),(8,1,1),(9,1,0),(10,2,2),(11,3,1)],
[(0,2,1),(2,3,2),(8,1,1),(10,2,1)],
]
palette=['#CDEFF2','#80DEEA','#1D5F6E']
s=['<svg xmlns="http://www.w3.org/2000/svg" width="60" height="8" viewBox="0 0 60 8" shape-rendering="crispEdges">']
for i,frame in enumerate(cells):
    s.append(f'  <g id="surface-{i+1}">')
    for x,y,idx in frame:
        assert 0<=x<12 and 0<=y<8
        s.append(f'    <rect x="{i*12+x}" y="{y}" width="1" height="1" fill="{palette[idx]}"/>')
    s.append('  </g>')
s.append('</svg>')
out.write_text('\n'.join(s)+'\n')
