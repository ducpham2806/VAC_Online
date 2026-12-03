"""Build the original static VAC P2 pond-rim stone.

blender --background --python-exit-code 1 --python build_pond_rim_stone.py -- OUTPUT.glb
Ground contact is Blender Z=0 / Godot Y=0. This asset adds no collision.
"""

import math
from pathlib import Path
import sys

import bpy


PALETTE = {
    "StoneBase": "978476",
    "StoneWarm": "A59180",
    "StoneShade": "857467",
    "StoneTop": "AE9A87",
}

# Low, stable base and a broad off-centre top. The shift and angular irregularity
# prevent read as a symmetrical gem or gravel sphere.
PROFILE = (
    (.000, .123, .130, -.021, .004, -.05),
    (.038, .164, .166, -.012, .014, -.03),
    (.107, .209, .197, .002, .010, .04),
    (.177, .202, .209, .004, -.005, .10),
    (.247, .177, .181, .016, -.025, .14),
    (.304, .134, .133, .027, -.033, .17),
    (.332, .075, .068, .041, -.038, .19),
)
SIDES = 12


def material(name, tint):
    srgb = [int(tint[j:j+2],16)/255 for j in (0,2,4)]
    rgb = [v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in srgb]
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*rgb,1)
    m.use_nodes=True
    shader=m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value=m.diffuse_color
    shader.inputs["Roughness"].default_value=.91
    return m


def build():
    vertices=[]
    for row,(y,rx,rz,xo,zo,offset) in enumerate(PROFILE):
        for k in range(SIDES):
            a=k*math.tau/SIDES+offset
            shape=1+.045*math.cos(3*a+.36)+.036*math.sin(5*a-.48)
            slope=.011*math.cos(a-1.4)+.011*math.cos(2*a+.36)
            vary=.010*math.sin(3*a+.47+row*.57)
            z=y if row==0 else y+slope+vary
            vertices.append((xo+rx*shape*math.cos(a),zo+rz*shape*math.sin(a),z))
    peak=len(vertices)
    vertices.append((.055,-.038,.342))
    faces=[tuple(reversed(range(SIDES)))]
    colors=["StoneShade"]
    for row in range(len(PROFILE)-1):
        for k in range(SIDES):
            a,b=row*SIDES+k,row*SIDES+(k+1)%SIDES
            if (k+row)%3==0:
                patches=((a,b,a+SIDES),(b,b+SIDES,a+SIDES))
            else:
                patches=((a,b,b+SIDES),(a,b+SIDES,a+SIDES))
            faces.extend(patches)
            key=("StoneShade" if row==0 or k in (1,2,7) and row<=3 else
                 "StoneWarm" if k in (4,5,9,10) or row>=4 else "StoneBase")
            colors.extend((key, "StoneTop" if row==5 and k in (1,2,3,4) else key))
    last=(len(PROFILE)-1)*SIDES
    for k in range(SIDES):
        faces.append((last+k,last+(k+1)%SIDES,peak))
        colors.append("StoneTop" if k in (10,11,0,1,2,3,4) else "StoneWarm")
    lo=[min(v[i] for v in vertices) for i in range(3)]
    hi=[max(v[i] for v in vertices) for i in range(3)]
    cx,cz=(lo[0]+hi[0])/2,(lo[1]+hi[1])/2
    # Match the visual envelope of the existing pond rim primitive. Keep the
    # grounded contact patch level while centring the horizontal art pivot.
    vertices=[((x-cx)*.44/(hi[0]-lo[0]),(z-cz)*.44/(hi[1]-lo[1]),y*.35/hi[2])
              for x,z,y in vertices]
    mesh=bpy.data.meshes.new("PondRimStone")
    mesh.from_pydata(vertices,[],faces)
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid pond rim stone mesh")
    mesh.update()
    obj=bpy.data.objects.new("PondRimStone",mesh)
    bpy.context.collection.objects.link(obj)
    mats={}
    for key in dict.fromkeys(colors):
        mats[key]=len(mesh.materials)
        mesh.materials.append(material(key,PALETTE[key]))
    for face,key in zip(mesh.polygons,colors,strict=True):
        face.material_index=mats[key]
    return obj


def main():
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if len(args)!=1 or Path(args[0]).suffix.lower()!=".glb":
        raise SystemExit("Usage after --: OUTPUT.glb")
    target=Path(args[0]).resolve()
    target.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj=build()
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    result=bpy.ops.export_scene.gltf(filepath=str(target),export_format="GLB",use_selection=True,
                                    export_yup=True,export_cameras=False,export_lights=False)
    if "FINISHED" not in result or not target.is_file():
        raise RuntimeError(f"Pond rim stone GLB export failed: {target}")
    print(f"VAC_RIM_STONE_EXPORT {target}",flush=True)


if __name__=="__main__":
    main()
