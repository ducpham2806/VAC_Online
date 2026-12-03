"""Build a standalone low-poly chibi Điền chủ head for VAC P2.

blender -b --python-exit-code 1 --python build_farmer_head.py -- OUTPUT.glb

Only the head from farm.gd _farmer. Blender -Y maps to a front-facing
Godot +Z. The neck bottom is at Y=0; no hat, torso, or runtime placement.
"""

import math
from pathlib import Path
import sys

import bpy


NAME = "FarmerHead"
ANGLES = sorted([math.tau*k/24 for k in range(24)] + [.11, .18, math.tau-.18, math.tau-.11])
# Height, head half-width, forward depth, rear depth, nose relief.
HEAD = (
    (0., .086, .083, .078, 0.),
    (.031, .103, .086, .093, 0.),
    (.075, .126, .117, .129, 0.),
    (.128, .147, .144, .162, 0.),
    (.139, .152, .149, .170, 0.),
    (.152, .152, .152, .181, 0.),
    (.195, .164, .169, .200, .020),
    (.221, .174, .169, .215, .046),
    (.248, .178, .173, .212, .010),
    (.284, .174, .172, .197, 0.),
    (.321, .157, .153, .177, 0.),
    (.360, .139, .136, .151, 0.),
    (.395, .083, .087, .108, 0.),
)
PALETTE = {
    "SkinBase": "DFAB76",
    "SkinShade": "C89064",
    "SkinLight": "E7B37E",
    "SkinNose": "D8A16E",
    "EarSkin": "D9A370",
    "EarShade": "BE875F",
    "HairDark": "3D302C",
    "HairWarm": "524036",
    "EyeBrown": "3C2D24",
    "MouthSoft": "AB7158",
}


def matte(name):
    code = PALETTE[name]
    srgb = (int(code[i:i + 2], 16) / 255. for i in (0, 2, 4))
    rgb = tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in srgb)
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1.)
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Roughness"].default_value = .95
    return mat


def make():
    vertices, faces, tones = [], [], []

    def point(x, z, y):
        vertices.append((x, -z, y))
        return len(vertices) - 1

    def tri(a, b, c, tone):
        faces.append((a, b, c))
        tones.append(tone)

    def rings_to_shell(rings, bottom, top, swatch, root_tone, top_tone):
        n = len(rings[0])
        for k in range(n):
            after = (k+1) % n
            tri(bottom, rings[0][after], rings[0][k], root_tone)
            for row in range(len(rings)-1):
                a,b = rings[row][k],rings[row][after]
                c,d = rings[row+1][after],rings[row+1][k]
                if (k+row) % 2:
                    tri(a,b,d,swatch(row,k,False))
                    tri(b,c,d,swatch(row,k,True))
                else:
                    tri(a,b,c,swatch(row,k,False))
                    tri(a,c,d,swatch(row,k,True))
            tri(rings[-1][k],rings[-1][after],top,top_tone)

    def skin(row,k,second):
        a, b = ANGLES[k], ANGLES[(k+1) % len(ANGLES)]
        phi = (a+(b if b>a else math.tau))/2
        front, side = math.cos(phi), abs(math.sin(phi))
        # A cap sculpted with the same head surface, an uneven temple line.
        fringe = .294 + .046 * max(0.,front) - .092 * max(0.,-front)
        if front > .55:
            fringe += .012 * math.sin(3*phi)
        near = (HEAD[row][0]+HEAD[row+1][0])/2
        if near > fringe:
            return "HairWarm" if (k+row*2) % 11 in (1,2,3) else "HairDark"
        if row == 4 and (phi < .19 or phi > math.tau-.19):
            return "MouthSoft"
        if row in (6,7) and (phi < .19 or phi > math.tau-.19):
            return "SkinNose"
        if row > 4 and front > .62 and (k+row) % 7 in (1,2) and second:
            return "SkinLight"
        if front < -.31 or (side > .84 and (k+row) % 8 in (0,1,2)):
            return "SkinShade"
        return "SkinBase"

    rings = []
    for height, width, front, back, nose in HEAD:
        ring = []
        for a in ANGLES:
            sn, cs = math.sin(a), math.cos(a)
            x = width*math.copysign(abs(sn)**.8,sn)
            dz = (front if cs >= 0 else back)*math.copysign(abs(cs)**.86,cs)
            if nose:
                away = min(a,math.tau-a)
                dz += nose*math.exp(-(away/.155)**2)
            ring.append(point(x,dz,height))
        rings.append(ring)
    rings_to_shell(rings,point(0,0,0),point(0,-.028,.42),skin,"SkinShade","HairDark")

    # Physically overlapping closed solids instead of hovering decorations:
    # ears intrude well past the side of the head, eyes are inset into cheeks.
    def ovoid(center, axes, latitudes, swatch, end_tone):
        x,z,y = center
        rx,rz,ry = axes
        rings = []
        for lat in latitudes:
            level = math.sin(lat)
            scale = math.cos(lat)
            rings.append([point(x+rx*scale*math.sin(math.tau*k/8),
                                z+rz*scale*math.cos(math.tau*k/8),y+ry*level)
                          for k in range(8)])
        rings_to_shell(rings,point(x,z,y-ry),point(x,z,y+ry),swatch,end_tone,end_tone)

    for side in (-1,1):
        ovoid((side*.174,.008,.203),(.046,.048,.065),(-.69,0.,.70),
              lambda r,k,t: "EarShade" if r == 1 and (k in (0,7) and t) else "EarSkin","EarSkin")
        ovoid((side*.069,.164,.254),(.026,.015,.022),(-.63,0.,.67),
              lambda r,k,t: "EyeBrown","EyeBrown")

    mesh = bpy.data.meshes.new(NAME)
    mesh.from_pydata(vertices, [], faces)
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid farmer head mesh")
    mesh.update()
    obj = bpy.data.objects.new(NAME, mesh)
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
    output.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj = make()
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    result = bpy.ops.export_scene.gltf(filepath=str(output),export_format="GLB",
                                        use_selection=True,export_yup=True,
                                        export_cameras=False,export_lights=False)
    if "FINISHED" not in result or not output.is_file():
        raise RuntimeError(f"Farmer head export failed: {output}")
    print(f"VAC_FARMER_HEAD_EXPORT {output}",flush=True)


if __name__ == "__main__":
    main()
