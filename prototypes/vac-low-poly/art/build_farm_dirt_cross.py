"""Build the unified VAC P2 farm path cross in legacy map coordinates.

blender --background --python-exit-code 1 --python build_farm_dirt_cross.py -- OUTPUT.glb
The X/Z pivot remains at the farm origin, not the bounds centre. No collision.
"""

import math
from pathlib import Path
import sys

import bpy


# Exact perimeter extrema are owned by the two original farm.gd path blocks.
X = (-5.325, -3.81, -2.14, -.825, -.28, .23, .825, 2.28, 3.79, 5.325)
Z = (-4.75, -3.62, -2.53, -1.47, -.83, -.17, 1.16, 2.43, 3.69, 4.95)
PALETTE = {
    "PackedOchre": "C9A170",
    "EarthSun": "CEAA79",
    "EarthWarm": "BF9466",
    "EarthBank": "B4885C",
}
INSET = .024


def grid():
    # Enumerate the union once; the central intersection is not a second mesh.
    cells = []
    for ix in range(len(X)-1):
        for iz in range(len(Z)-1):
            x,z = (X[ix]+X[ix+1])/2,(Z[iz]+Z[iz+1])/2
            if -1.47 < z < -.17 or -.825 < x < .825:
                cells.append((ix,iz,((ix,iz),(ix,iz+1),(ix+1,iz+1),(ix+1,iz))))
    return cells


def split(quad, reverse_diagonal):
    a,b,c,d=quad
    return ((a,b,d),(b,c,d)) if reverse_diagonal else ((a,b,c),(a,c,d))


def swatch(name):
    code=PALETTE[name]
    srgb=[int(code[i:i+2],16)/255 for i in (0,2,4)]
    rgb=[c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in srgb]
    mat=bpy.data.materials.new(name)
    mat.diffuse_color=(*rgb,1)
    mat.use_nodes=True
    shader=mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value=mat.diffuse_color
    shader.inputs["Roughness"].default_value=.93
    return mat


def make():
    cells=grid()
    points=sorted({v for _,_,quad in cells for v in quad})
    # Reciprocal edges are interior. Directed exterior edges give the inward
    # normal (dz, -dx) in the horizontal plane, even at re-entrant corners.
    perimeter=set()
    for _,_,quad in cells:
        for a,b in zip(quad,quad[1:]+quad[:1]):
            if (b,a) in perimeter:
                perimeter.remove((b,a))
            else:
                perimeter.add((a,b))
    perimeter=sorted(perimeter)
    offsets={}
    for a,b in perimeter:
        ax,az=X[a[0]],Z[a[1]]
        bx,bz=X[b[0]],Z[b[1]]
        length=math.hypot(bx-ax,bz-az)
        inward=((bz-az)/length,(ax-bx)/length)
        for vertex in (a,b):
            offsets.setdefault(vertex,set()).add(inward)
    vertices=[]
    lookup={}
    def register(layer,coord,y,x,z):
        lookup[layer,coord]=len(vertices)
        # Blender Z up, glTF/Godot Y up.
        vertices.append((x,-z,y))
    for i,j in points:
        x,z=X[i],Z[j]
        shifts=sorted(offsets.get((i,j),()))
        nx,nz=(sum(n[k] for n in shifts) for k in (0,1))
        height=.036+.0025*math.sin(.78*x+1.39*z)+.0017*math.cos(1.16*x-.86*z)
        register("top",(i,j),height,x+INSET*nx,z+INSET*nz)
        register("floor",(i,j),0.,x,z)
        if shifts:
            register("shoulder",(i,j),.020+.0007*math.sin(x+z),x,z)

    faces,materials=[],[]
    def emit(triangle,name):
        faces.append(triangle)
        materials.append(name)

    for i,j,quad in cells:
        diagonal=bool((i+j)%2)
        up=split(tuple(lookup["top",v] for v in quad),diagonal)
        down=split(tuple(lookup["floor",v] for v in quad),diagonal)
        value=math.sin(i*.88+j*.48)+.42*math.cos(j*.73-i*.61)
        shade="EarthSun" if value>.69 else ("EarthWarm" if value<-.64 else "PackedOchre")
        for index,triangle in enumerate(up):
            emit(triangle,"PackedOchre" if index==1 and (i+2*j)%5==0 else shade)
        for triangle in down:
            emit(tuple(reversed(triangle)),"EarthBank")
    for a,b in perimeter:
        for lower,upper,material in (("floor","shoulder","EarthBank"),("shoulder","top","EarthWarm")):
            a0,b0=lookup[lower,a],lookup[lower,b]
            a1,b1=lookup[upper,a],lookup[upper,b]
            emit((a0,b0,b1),material)
            emit((a0,b1,a1),material)

    mesh=bpy.data.meshes.new("FarmDirtCross")
    mesh.from_pydata(vertices,[],faces)
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid farm path geometry")
    mesh.update()
    obj=bpy.data.objects.new("FarmDirtCross",mesh)
    bpy.context.collection.objects.link(obj)
    indices={}
    for key in dict.fromkeys(materials):
        indices[key]=len(mesh.materials)
        mesh.materials.append(swatch(key))
    for polygon,key in zip(mesh.polygons,materials,strict=True):
        polygon.material_index=indices[key]
    return obj


def main():
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if len(args)!=1 or Path(args[0]).suffix.lower()!=".glb":
        raise SystemExit("Usage after --: OUTPUT.glb")
    target=Path(args[0]).resolve()
    target.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj=make()
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    result=bpy.ops.export_scene.gltf(filepath=str(target),export_format="GLB",use_selection=True,
                                    export_yup=True,export_cameras=False,export_lights=False)
    if "FINISHED" not in result or not target.is_file():
        raise RuntimeError(f"Farm path GLB export failed: {target}")
    print(f"VAC_FARM_PATH_EXPORT {target}",flush=True)


if __name__=="__main__":
    main()
