"""Build one standalone VAC P2 Điền chủ work sleeve.

blender -b --python-exit-code 1 --python build_farmer_work_sleeve.py -- OUTPUT.glb

Matches the shoulder-to-cuff art envelope of each small _farmer arm.
It is a left/right-neutral tapered sleeve with a physical recessed cuff,
not a hand, rig, or scene replacement. Godot +Z is the front.
"""

import math
from pathlib import Path
import sys

import bpy


NAME = "FarmerWorkSleeve"
SIDES = 20
# Profile runs from the inner cuff's ceiling down and out around the
# rolled cuff, then up the tapered cloth toward the shoulder cut.
# Columns: height, half-width, foredepth, rear depth, front fold raise.
PROFILE = (
    (.049, .039, .040, .040, 0.),
    (.014, .043, .044, .044, 0.),
    (.000, .049, .050, .050, 0.),
    (.000, .061, .060, .059, 0.),
    (.009, .066, .063, .061, 0.),
    (.031, .066, .064, .063, .002),
    (.039, .064, .062, .061, .001),
    (.062, .067, .066, .066, .002),
    (.106, .072, .070, .073, .006),
    (.131, .071, .071, .073, .005),
    (.164, .079, .077, .079, .007),
    (.198, .086, .083, .085, .005),
    (.246, .090, .090, .090, 0.),
    (.284, .083, .087, .086, .001),
    (.300, .073, .074, .076, 0.),
)
PALETTE = {
    "SleeveTerracotta": "A55340",
    "SleeveShade": "954B3A",
    "SleeveWarm": "AB5843",
    "SleeveFrontFold": "B16049",
    "SleeveShoulder": "A25742",
    "SleeveFoldedCuff": "AA5A45",
    "SleeveCuffInside": "743C31",
    "SleeveCuffWall": "8E4738",
}


def matte(name):
    code = PALETTE[name]
    srgb = (int(code[i:i + 2],16)/255 for i in (0,2,4))
    rgb = tuple(v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in srgb)
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb,1.)
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Roughness"].default_value = .95
    return mat


def cloth(row, sector, second):
    front = math.cos(math.tau*(sector+.5)/SIDES)
    xside = min(sector,SIDES-1-sector)
    if row == 0:
        return "SleeveCuffInside"
    if row in (1,2):
        return "SleeveCuffWall"
    if row in (3,4):
        return "SleeveFoldedCuff"
    if row == 5:
        return "SleeveShade"
    if row in (7,9,10) and front > .2:
        return "SleeveFrontFold" if xside in (0,1,2) else "SleeveWarm"
    if row == 8 and front > .15:
        return "SleeveShade" if second else "SleeveTerracotta"
    if row >= 12:
        return "SleeveShoulder" if front < .6 else "SleeveTerracotta"
    if front < -.45:
        return "SleeveShade"
    return "SleeveWarm" if front > .7 else "SleeveTerracotta"


def make():
    vertices, faces, tones = [],[],[]
    for row, (h,width,front,back,lift) in enumerate(PROFILE):
        for k in range(SIDES):
            a = math.tau*k/SIDES
            sn,cs = math.sin(a),math.cos(a)
            x = width*math.copysign(abs(sn)**.82,sn)
            z = (front if cs >= 0 else back)*math.copysign(abs(cs)**.84,cs)
            z += lift * max(0.,cs)**9
            fold = max(0.,cs) * (1.-.7*abs(sn))
            y = h + ({7:-.008,8:-.012,9:.004,10:.011,11:.005}.get(row,0.) * fold)
            vertices.append((x,-z,y))
    cavity, shoulder = len(vertices),len(vertices)+1
    vertices.extend(((0.,0.,.055),(0.,0.,.300)))
    for k in range(SIDES):
        after = (k+1)%SIDES
        faces.append((cavity,after,k))
        tones.append("SleeveCuffInside")
        for row in range(len(PROFILE)-1):
            a,b = row*SIDES+k,row*SIDES+after
            c,d = b+SIDES,a+SIDES
            if (row+k)%2:
                faces.extend(((a,b,d),(b,c,d)))
            else:
                faces.extend(((a,b,c),(a,c,d)))
            tones.extend((cloth(row,k,False),cloth(row,k,True)))
        last = (len(PROFILE)-1)*SIDES
        faces.append((last+k,last+after,shoulder))
        tones.append("SleeveShoulder")

    mesh = bpy.data.meshes.new(NAME)
    mesh.from_pydata(vertices,[],faces)
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid farmer sleeve topology")
    mesh.update()
    obj = bpy.data.objects.new(NAME,mesh)
    bpy.context.collection.objects.link(obj)
    indices = {}
    for tone in dict.fromkeys(tones):
        indices[tone] = len(mesh.materials)
        mesh.materials.append(matte(tone))
    for poly,tone in zip(mesh.polygons,tones,strict=True):
        poly.material_index = indices[tone]
    return obj


def main():
    args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if len(args) != 1 or Path(args[0]).suffix.lower() != ".glb":
        raise SystemExit("Usage after --: OUTPUT.glb")
    output = Path(args[0]).resolve()
    output.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj = make()
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    result = bpy.ops.export_scene.gltf(filepath=str(output),export_format="GLB",
                                        use_selection=True,export_yup=True,
                                        export_cameras=False,export_lights=False)
    if "FINISHED" not in result or not output.is_file():
        raise RuntimeError(f"Farmer work sleeve GLB export failed: {output}")
    print(f"VAC_FARMER_WORK_SLEEVE_EXPORT {output}",flush=True)


if __name__ == "__main__":
    main()
