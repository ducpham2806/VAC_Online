"""Build the standalone 24-sided VAC P2 earthen pond bank.

blender --background --python-exit-code 1 --python build_pond_earth_bank.py -- OUTPUT.glb
The complete disc inherits the period and phase of the separate water inset.
No water, collision, animation, or scene placement.
"""

import math
from pathlib import Path
import sys

import bpy


SIDES = 24
X_SPAN = 4.52
Z_SPAN = 3.42
PALETTE = {
    "BankClay": "AD885B",
    "BankShade": "B49261",
    "BankSurface": "BC9A66",
    "BankSun": "C4A171",
}


def material(name):
    code = PALETTE[name]
    srgb = [int(code[i:i+2],16)/255 for i in (0,2,4)]
    rgb = [v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in srgb]
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb,1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Roughness"].default_value = .95
    return mat


def side_swatch(row, k, tri):
    if row == 0:
        return "BankClay" if k not in (4,5,6,17,18) else "BankShade"
    if row == 1:
        return "BankShade" if k not in (4,5,6,15,16,17) or tri == 1 else "BankSurface"
    if row == 2:
        return "BankSun" if k in (3,4,5,6,17,18) else (
            "BankShade" if k in (9,10,21,22) and tri==0 else "BankSurface")
    if row == 3 and k in (3,4,5,6,17,18) and (k!=3 or tri==0):
        return "BankSun"
    return "BankSurface"


def make():
    # (planar radius scale, height in Blender Z); the entire top stays level
    # so the previous water inset may seat at +.150 without obstruction.
    profile = ((.97,0.),(.985,.085),(1.,.170),(.88,.170),(.42,.170))
    vertices = []
    for scale,h in profile:
        for sector in range(SIDES):
            a=math.tau*sector/SIDES
            vertices.append((X_SPAN*.5*scale*math.cos(a),Z_SPAN*.5*scale*math.sin(a),h))
    floor=len(vertices)
    vertices.append((0,0,0))
    top=len(vertices)
    vertices.append((0,0,.17))

    faces,names=[],[]
    for k in range(SIDES):
        next_k=(k+1)%SIDES
        faces.append((floor,next_k,k))
        names.append("BankClay")
        for row in range(len(profile)-1):
            a,b=row*SIDES+k,row*SIDES+next_k
            faces.extend(((a,b,b+SIDES),(a,b+SIDES,a+SIDES)))
            names.extend(side_swatch(row,k,t) for t in (0,1))
        a=(len(profile)-1)*SIDES
        faces.append((a+k,a+next_k,top))
        names.append("BankSurface")

    mesh=bpy.data.meshes.new("PondEarthBank")
    mesh.from_pydata(vertices,[],faces)
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid pond bank topology")
    mesh.update()
    obj=bpy.data.objects.new("PondEarthBank",mesh)
    bpy.context.collection.objects.link(obj)
    idx={}
    for name in dict.fromkeys(names):
        idx[name]=len(mesh.materials)
        mesh.materials.append(material(name))
    for polygon,name in zip(mesh.polygons,names,strict=True):
        polygon.material_index=idx[name]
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
    result=bpy.ops.export_scene.gltf(filepath=str(output),export_format="GLB",use_selection=True,
                                    export_yup=True,export_cameras=False,export_lights=False)
    if "FINISHED" not in result or not output.is_file():
        raise RuntimeError(f"Pond earth bank GLB export failed: {output}")
    print(f"VAC_EARTH_BANK_EXPORT {output}",flush=True)


if __name__=="__main__":
    main()
