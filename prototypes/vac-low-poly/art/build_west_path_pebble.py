"""Build a dry, flat, low-poly western path accent for VAC P2.

blender --background --python-exit-code 1 --python build_west_path_pebble.py -- OUTPUT.glb
Standalone original artwork: not the taller pond rim stone, and no collision.
"""

import math
from pathlib import Path
import sys

import bpy


PALETTE = {
    "DryTaupe": "9C8A75",
    "DryOlive": "8C856F",
    "WeatheredTop": "AD9E89",
    "UnderStone": "7E6D5C",
}

# Nonuniform angular spacing gives one blunter and one tapering end.
ANGLES = (.13,.68,1.34,1.95,2.58,3.12,3.66,4.27,4.92,5.54)
SHAPE = (1.,.91,1.07,.94,.99,.95,.98,.93,1.09,.98)
PROFILE = (
    # Z-up heights, asymmetric X/Y radial spread and horizontal shift.
    (.000,.083,.066,-.009,.005,.00),
    (.015,.116,.088,-.006,.002,.00),
    (.044,.133,.107,.000,.000,.04),
    (.070,.125,.095,.005,-.002,.06),
    (.091,.103,.076,.009,-.004,.08),
    (.105,.065,.047,.017,-.013,.08),
)


def swatch(name):
    raw=PALETTE[name]
    srgb=[int(raw[j:j+2],16)/255 for j in (0,2,4)]
    rgb=[c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in srgb]
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*rgb,1)
    m.use_nodes=True
    shader=m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value=m.diffuse_color
    shader.inputs["Roughness"].default_value=.94
    return m


def shape():
    sides=len(ANGLES)
    vertices=[]
    for r,(h,rx,ry,cx,cy,turn) in enumerate(PROFILE):
        for i,a in enumerate(ANGLES):
            a+=turn
            a_s, a_c=math.sin(a),math.cos(a)
            factor=SHAPE[i]*(1+.043*a_c-.036*a_s)
            # A low continuous tilted crown, rather than a tall knapped profile.
            mound=(.004*math.cos(a+.57)+.003*math.sin(2*a+.21)) if r else 0.
            vertices.append((cx+rx*factor*a_c,cy+ry*factor*a_s,h+mound))
    top=len(vertices)
    vertices.append((.019,-.013,.107))
    faces=[tuple(reversed(range(sides)))]
    labels=["UnderStone"]
    for r in range(len(PROFILE)-1):
        for i in range(sides):
            a,b=r*sides+i,r*sides+(i+1)%sides
            faces.extend(((a,b,b+sides),(a,b+sides,a+sides)))
            key=("UnderStone" if r==0 else
                 "DryOlive" if i in (3,4,8) and r<4 else
                 "WeatheredTop" if r>=3 and i in (0,1,5,6,7) else "DryTaupe")
            labels.extend((key,key))
    base=(len(PROFILE)-1)*sides
    for i in range(sides):
        faces.append((base+i,base+(i+1)%sides,top))
        labels.append("DryTaupe" if i in (2,3,4,8) else "WeatheredTop")

    min_x,min_y=min(p[0] for p in vertices),min(p[1] for p in vertices)
    max_x,max_y=max(p[0] for p in vertices),max(p[1] for p in vertices)
    max_z=max(p[2] for p in vertices)
    cx,cy=(min_x+max_x)/2,(min_y+max_y)/2
    final=[((x-cx)*.27/(max_x-min_x),(y-cy)*.22/(max_y-min_y),z*.11/max_z)
           for x,y,z in vertices]
    mesh=bpy.data.meshes.new("WestPathPebble")
    mesh.from_pydata(final,[],faces)
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid west path pebble topology")
    mesh.update()
    obj=bpy.data.objects.new("WestPathPebble",mesh)
    bpy.context.collection.objects.link(obj)
    indices={}
    for key in dict.fromkeys(labels):
        indices[key]=len(mesh.materials)
        mesh.materials.append(swatch(key))
    for face,key in zip(mesh.polygons,labels,strict=True):
        face.material_index=indices[key]
    return obj


def main():
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if len(args)!=1 or Path(args[0]).suffix.lower()!=".glb":
        raise SystemExit("Usage after --: OUTPUT.glb")
    target=Path(args[0]).resolve()
    target.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj=shape()
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    result=bpy.ops.export_scene.gltf(filepath=str(target),export_format="GLB",use_selection=True,
                                    export_yup=True,export_cameras=False,export_lights=False)
    if "FINISHED" not in result or not target.is_file():
        raise RuntimeError(f"West path pebble GLB export failed: {target}")
    print(f"VAC_WEST_PATH_PEBBLE_EXPORT {target}",flush=True)


if __name__=="__main__":
    main()
