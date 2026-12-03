"""Build a standalone VAC P2 terracotta crock with a genuinely open mouth.

blender --background --python-exit-code 1 --python build_clay_jar.py -- OUTPUT.glb
"""

import math
from pathlib import Path
import sys

import bpy


PALETTE = {
    "Clay": "B06847",
    "ClayLight": "BC7550",
    "ClayShade": "A25B3F",
    "Foot": "955137",
    "Rim": "C3895C",
    "InnerClay": "754B37",
    "InnerShade": "5C3E2D",
}

# The outer profile runs up and over the rolled lip into the continuous interior.
PROFILE = (
    (.104,.000,"Foot"),
    (.122,.010,"Foot"),
    (.130,.025,"ClayShade"),
    (.158,.053,"Clay"),
    (.180,.090,"Clay"),
    (.198,.133,"Clay"),
    (.208,.185,"Clay"),
    (.209,.229,"Clay"),
    (.199,.276,"Clay"),
    (.176,.321,"Clay"),
    (.151,.352,"ClayShade"),
    (.119,.378,"Clay"),
    (.107,.400,"Rim"),
    (.115,.426,"Rim"),
    (.121,.447,"Rim"),
    (.117,.466,"Rim"),
    (.102,.472,"Rim"),
    (.082,.469,"InnerClay"),
    (.077,.454,"InnerClay"),
    (.077,.425,"InnerShade"),
    (.087,.391,"InnerShade"),
    (.104,.354,"InnerShade"),
    (.106,.301,"InnerShade"),
    (.078,.264,"InnerShade"),
)
SIDES = 18


def swatch(key):
    code = PALETTE[key]
    srgb = [int(code[i:i+2],16)/255 for i in (0,2,4)]
    rgb = [v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in srgb]
    material = bpy.data.materials.new(key)
    material.diffuse_color = (*rgb,1)
    material.use_nodes = True
    shader = material.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = material.diffuse_color
    shader.inputs["Roughness"].default_value = .91
    return material


def clay_shade(key, side, row):
    if key != "Clay":
        return key
    if side in (2,3,10) or (side==12 and row<=5):
        return "ClayShade"
    if side in (5,7,15) or (side==4 and row>=7) or (side==16 and row<=6):
        return "ClayLight"
    return "Clay"


def make_mesh():
    vertices = []
    for row,(radius,height,_) in enumerate(PROFILE):
        for k in range(SIDES):
            a = k*math.tau/SIDES + .038
            roundness = 1 + .019*math.cos(3*a+.6) + .014*math.sin(4*a-.4)
            # Tiny hand-thrown variation, subtly smaller up at the collar.
            bias = .006*math.sin(3*a+.2)*math.sin(math.pi*height/.472) if 0<row<16 else 0
            vertices.append((radius*roundness*math.cos(a), .989*radius*roundness*math.sin(a),
                             height+bias))
    min_x,min_y = min(p[0] for p in vertices),min(p[1] for p in vertices)
    max_x,max_y = max(p[0] for p in vertices),max(p[1] for p in vertices)
    cx,cy = (min_x+max_x)/2,(min_y+max_y)/2
    centred = [(x-cx,y-cy,z) for x,y,z in vertices]
    faces = [tuple(reversed(range(SIDES)))]
    slots = ["Foot"]
    for row,(_,_,key) in enumerate(PROFILE[:-1]):
        for k in range(SIDES):
            a,b = row*SIDES+k,row*SIDES+(k+1)%SIDES
            faces.append((a,b,b+SIDES,a+SIDES))
            slots.append(clay_shade(key,k,row))
    # Floor of the cavity: this closes the shell far below the visible mouth.
    faces.append(tuple(range(len(vertices)-SIDES,len(vertices))))
    slots.append("InnerShade")
    mesh = bpy.data.meshes.new("ClayJar")
    mesh.from_pydata(centred,[],faces)
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid clay jar mesh")
    mesh.update()
    obj = bpy.data.objects.new("ClayJar",mesh)
    bpy.context.collection.objects.link(obj)
    indices = {}
    for key in dict.fromkeys(slots):
        indices[key] = len(mesh.materials)
        mesh.materials.append(swatch(key))
    for polygon,key in zip(mesh.polygons,slots,strict=True):
        polygon.material_index = indices[key]
    return obj


def main():
    args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if len(args)!=1 or Path(args[0]).suffix.lower()!=".glb":
        raise SystemExit("Usage after --: OUTPUT.glb")
    target = Path(args[0]).resolve()
    target.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj = make_mesh()
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    result = bpy.ops.export_scene.gltf(filepath=str(target),export_format="GLB",
                                      use_selection=True,export_yup=True,
                                      export_cameras=False,export_lights=False)
    if "FINISHED" not in result or not target.is_file():
        raise RuntimeError(f"Clay jar GLB export failed: {target}")
    print(f"VAC_CLAY_JAR_EXPORT {target}",flush=True)


if __name__ == "__main__":
    main()
