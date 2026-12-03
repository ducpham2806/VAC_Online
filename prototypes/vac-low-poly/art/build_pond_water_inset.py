"""Build VAC's standalone single-shell 24-sided pond water inset.

blender --background --python-exit-code 1 --python build_pond_water_inset.py -- OUTPUT.glb
No bank, reflection shader, collision, animation, or game attachment.
"""

import math
from pathlib import Path
import sys

import bpy


SIDES = 24
OUTER = (4.25, 3.21)
INNER = (3.70, 2.67)
PALETTE = {
    "OuterWater": "50897E",
    "OuterShade": "4D857B",
    "InnerWater": "37796E",
    "InnerLight": "3A7C71",
}


def material(name):
    raw = PALETTE[name]
    srgb = [int(raw[k:k+2],16)/255 for k in (0,2,4)]
    rgb = [x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in srgb]
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb,1)
    m.use_nodes = True
    shader = m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = m.diffuse_color
    shader.inputs["Roughness"].default_value = .96
    shader.inputs["Specular IOR Level"].default_value = 0.0
    return m


def surface_color(row, sector, triangle):
    # Restrained, adjacent groups of colour, not a checkerboard or ripple.
    if row == 0:
        return "OuterShade"
    if row == 1:
        return "OuterShade" if sector in (2,3,4,13,14) else "OuterWater"
    if row == 2:
        return "OuterWater"
    if row == 3:
        if sector in (4,5,6,7,8) or sector in (16,17) and triangle == 0:
            return "InnerLight"
    elif row == 4:
        if sector in (5,6,7) or sector in (4,8) and triangle == 1:
            return "InnerLight"
    return "InnerWater"


def make():
    # Original outer-cylinder taper: .485/.500 radius ratio at the footing.
    # A narrow .012-unit shoulder rises to the full-sized, level inner oval.
    profile = (
        (OUTER[0]*.97, OUTER[1]*.97, 0.0),
        (OUTER[0], OUTER[1], .040),
        (INNER[0]+.024, INNER[1]+.024, .040),
        (INNER[0], INNER[1], .0445),
        (INNER[0]*.69, INNER[1]*.69, .0445),
        (INNER[0]*.33, INNER[1]*.33, .0445),
    )
    verts = []
    for x,z,y in profile:
        for sector in range(SIDES):
            a = math.tau * sector / SIDES
            # Blender Z-up; +Y of the ring becomes Godot -Z.
            verts.append((x*.5*math.cos(a), z*.5*math.sin(a), y))
    bottom = len(verts)
    verts.append((0,0,0))
    top = len(verts)
    verts.append((0,0,.0445))
    faces, swatches = [], []
    for k in range(SIDES):
        following = (k+1)%SIDES
        faces.append((bottom, following, k))
        swatches.append("OuterShade")
        for row in range(len(profile)-1):
            a,b = row*SIDES+k, row*SIDES+following
            faces.extend(((a,b,b+SIDES),(a,b+SIDES,a+SIDES)))
            swatches.extend(surface_color(row,k,t) for t in (0,1))
        last = (len(profile)-1)*SIDES
        faces.append((last+k,last+following,top))
        swatches.append("InnerLight" if k in (5,6) else "InnerWater")

    mesh = bpy.data.meshes.new("PondWaterInset")
    mesh.from_pydata(verts,[],faces)
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid pond inset topology")
    mesh.update()
    obj = bpy.data.objects.new("PondWaterInset",mesh)
    bpy.context.collection.objects.link(obj)
    indices = {}
    for name in dict.fromkeys(swatches):
        indices[name]=len(mesh.materials)
        mesh.materials.append(material(name))
    for face,name in zip(mesh.polygons,swatches,strict=True):
        face.material_index=indices[name]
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
        raise RuntimeError(f"Pond water inset GLB export failed: {target}")
    print(f"VAC_WATER_INSET_EXPORT {target}",flush=True)


if __name__=="__main__":
    main()
