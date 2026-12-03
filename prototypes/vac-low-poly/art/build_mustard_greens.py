"""Build the standalone mature green mustard representation for VAC P2.

blender -b --python-exit-code 1 --python build_mustard_greens.py -- OUTPUT.glb

An original Cải Xanh rosette for the art of existing CROP_05, not a new
crop, a second variant, or a scene update. Eight edible leaves each
include their grounded petiole and pale sculpted centre rib.
"""

import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


NAME = "MustardGreens"
UP = Vector((0.,0.,1.))
PALETTE = {
    "MustardPetiole": "A1B475",
    "MustardRib": "9FB879",
    "MustardRibShade": "7C9B63",
    "MustardLeaf": "557E4C",
    "MustardLeafDeep": "437146",
    "MustardLeafSun": "668E53",
    "MustardLeafBack": "466D46",
}
# Angle in Blender's horizontal plane, distal radius, tip height,
# blade width multiplier, and slight lateral drift at the distal tip.
LEAVES = (
    (.17,.285,.289,1.03, .012),
    (.93,.245,.355,.99,-.014),
    (1.69,.275,.274,1.12,.016),
    (2.45,.195,.405,.94,-.010),
    (3.28,.290,.306,1.09,.019),
    (4.02,.262,.337,.96,.010),
    (4.67,.246,.352,1.08,-.015),
    (5.53,.211,.407,.92,-.014),
)
# Radial/height progress and cross-sectional half-width/thickness.
PROFILE = (
    (0.,0.,.008,.004),
    (.07,.14,.009,.005),
    (.17,.31,.016,.005),
    (.33,.51,.049,.0055),
    (.50,.68,.070,.0068),
    (.65,.83,.077,.0075),
    (.80,.96,.060,.0060),
    (.94,1.02,.032,.0035),
)
# Perimeter is Counterclockwise in (width, normal). The four central
# upper vertices lift and give the pale rib a real narrow raised facet.
CROSS = (
    (-1.,0.),(-.53,-.46),(0.,-.58),(.53,-.46),(1.,0.),
    (.70,.22),(.34,.45),(.115,.99),(0.,1.22),
    (-.115,.99),(-.34,.45),(-.70,.22),
)


def matte(name):
    code = PALETTE[name]
    srgb = (int(code[i:i+2],16)/255 for i in (0,2,4))
    rgb = tuple(v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in srgb)
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb,1.)
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Roughness"].default_value = .95
    return mat


def surface(leaf, row, edge, second):
    if row == 0:
        return "MustardPetiole"
    if edge in (7,8):
        return "MustardRib" if row <= 5 else "MustardRibShade"
    if row == 1 and edge in (6,9):
        return "MustardRibShade"
    if edge <= 3:
        return "MustardLeafBack" if (edge+leaf+row)%4 else "MustardLeafDeep"
    flavor=(leaf+edge+row*3+int(second))%10
    if flavor in (2,3,9):
        return "MustardLeafSun"
    if flavor in (6,7):
        return "MustardLeafDeep"
    return "MustardLeaf"


def make():
    verts,faces,tones = [],[],[]
    n=len(CROSS)

    def vertex(v):
        verts.append(tuple(v))
        return len(verts)-1

    def tri(a,b,c,tone):
        faces.append((a,b,c))
        tones.append(tone)

    for i,(angle,reaching,h,scale,drift) in enumerate(LEAVES):
        az=Vector((math.cos(angle),math.sin(angle),0.))
        width_dir=UP.cross(az)
        foot=az*(.0028+.00046*i)
        path=[foot+(reaching-foot.length)*frac*az+drift*frac**2*width_dir+y*h*UP
              for frac,y,_,_ in PROFILE]
        path.append(reaching*az+drift*width_dir+h*UP)
        rings=[]
        for row,(_,_,width,depth) in enumerate(PROFILE):
            if row == 0:
                normal=-az
            else:
                tangent=(path[row+1]-path[row-1]).normalized()
                normal=tangent.cross(width_dir).normalized()
            ring=[]
            for k,(w,d) in enumerate(CROSS):
                wave=0.
                swell=1.
                narrowing=1.
                if row >= 3:
                    if abs(w)>.33:
                        phase=math.sin(i*1.73+row*2.34+(k%5)*.66)
                        wave=.009*abs(w)**1.7*phase
                        swell=1.+.055*phase
                    if 0.<abs(w)<.12 and row >= 4:
                        narrowing=(.76,.67,.59,.47)[row-4]
                ring.append(vertex(path[row]+width_dir*(w*width*scale*swell*narrowing)
                                    +normal*(d*depth+wave)))
            rings.append(ring)
        start,end=vertex(path[0]),vertex(path[-1])
        for edge in range(n):
            next_edge=(edge+1)%n
            tri(start,rings[0][next_edge],rings[0][edge],"MustardPetiole")
            for row in range(len(rings)-1):
                a,b=rings[row][edge],rings[row][next_edge]
                c,d=rings[row+1][next_edge],rings[row+1][edge]
                if (i+row+edge)%2:
                    tri(a,b,d,surface(i,row,edge,False))
                    tri(b,c,d,surface(i,row,edge,True))
                else:
                    tri(a,b,c,surface(i,row,edge,False))
                    tri(a,c,d,surface(i,row,edge,True))
            color="MustardLeafBack" if edge<=3 else ("MustardRibShade" if edge in (7,8) else "MustardLeaf")
            tri(rings[-1][edge],rings[-1][next_edge],end,color)

    mesh=bpy.data.meshes.new(NAME)
    mesh.from_pydata(verts,[],faces)
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid mustard rosette topology")
    mesh.update()
    obj=bpy.data.objects.new(NAME,mesh)
    bpy.context.collection.objects.link(obj)
    indices={}
    for tone in dict.fromkeys(tones):
        indices[tone]=len(mesh.materials)
        mesh.materials.append(matte(tone))
    for poly,tone in zip(mesh.polygons,tones,strict=True):
        poly.material_index=indices[tone]
    return obj


def main():
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if len(args)!=1 or Path(args[0]).suffix.lower()!=".glb":
        raise SystemExit("Usage after --: OUTPUT.glb")
    output=Path(args[0]).resolve()
    output.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj=make()
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    result=bpy.ops.export_scene.gltf(filepath=str(output),export_format="GLB",
                                      use_selection=True,export_yup=True,
                                      export_cameras=False,export_lights=False)
    if "FINISHED" not in result or not output.is_file():
        raise RuntimeError(f"Mustard greens GLB export failed: {output}")
    print(f"VAC_MUSTARD_GREENS_EXPORT {output}",flush=True)


if __name__=="__main__":
    main()
