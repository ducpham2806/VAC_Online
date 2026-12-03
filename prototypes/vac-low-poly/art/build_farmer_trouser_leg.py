"""Build one freestanding VAC P2 Điền chủ work-trouser leg.

blender -b --python-exit-code 1 --python build_farmer_trouser_leg.py -- OUTPUT.glb

Matches only the two reused leg-prism envelopes in farm.gd _farmer. The
centered foot is at Y=0 and the folded cloth front faces Godot +Z. It has
no foot/shoe/character/rig/placement.
"""

import math
from pathlib import Path
import sys

import bpy


NAME = "FarmerTrouserLeg"
ANGLES = sorted([math.tau * k / 16 for k in range(16)] + [.135, math.tau - .135])
# Local height / cloth width radius / front depth / back depth / crease rise.
# Narrower outline below the knee and a seam rolled into the closed hem.
PROFILE = (
    (0., .058, .064, .061, 0.),
    (.012, .060, .065, .064, .001),
    (.026, .060, .064, .066, .002),
    (.035, .058, .064, .065, .003),
    (.093, .062, .067, .070, .004),
    (.151, .066, .074, .073, .007),
    (.184, .069, .070, .076, .008),
    (.218, .073, .081, .080, .008),
    (.281, .079, .080, .087, .007),
    (.356, .085, .089, .095, .006),
    (.420, .081, .087, .090, .003),
)
PALETTE = {
    "TrouserCloth": "694931",
    "TrouserBack": "5B402E",
    "TrouserShade": "604432",
    "TrouserWarm": "705038",
    "TrouserCrease": "78563D",
    "TrouserHem": "674A36",
}


def matte(name):
    code = PALETTE[name]
    srgb = (int(code[i:i + 2], 16) / 255 for i in (0, 2, 4))
    rgb = tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in srgb)
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1.)
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Roughness"].default_value = .95
    return mat


def shade(row, k, second):
    a, b = ANGLES[k], ANGLES[(k + 1) % len(ANGLES)]
    midpoint = (a + (b if b > a else math.tau)) / 2
    front = math.cos(midpoint)
    if row < 3:
        return "TrouserHem" if front > -.4 else "TrouserBack"
    if k in (0, len(ANGLES) - 1) and row > 3:
        return "TrouserCrease"
    if front < -.55:
        return "TrouserBack" if (k + row // 2) % 4 else "TrouserShade"
    if row == 6 and front > .25 and second:
        return "TrouserWarm"
    if row in (5, 7) and front > .2 and (k + row) % 3:
        return "TrouserShade"
    if front > .5:
        return "TrouserWarm" if second or front > .9 else "TrouserCloth"
    return "TrouserCloth" if (k + row // 2) % 4 else "TrouserShade"


def make():
    n = len(ANGLES)
    vertices, faces, tones = [], [], []
    for row, (h, width, front, back, rise) in enumerate(PROFILE):
        for a in ANGLES:
            sn, cs = math.sin(a), math.cos(a)
            x = width * math.copysign(abs(sn) ** .82, sn)
            z = (front if cs >= 0 else back) * math.copysign(abs(cs) ** .82, cs)
            z += rise * math.exp(-(min(a, math.tau - a)/.135) ** 2)
            # True small folded ridges across the knee. The short hem and
            # waist-cut caps stay level and no geometry enters a boot shape.
            y = h + (.008 * math.cos(2. * a) * max(0., cs) if row in (5, 6, 7) else 0.)
            vertices.append((x, -z, y))
    bottom, top = len(vertices), len(vertices) + 1
    vertices.extend(((0., 0., 0.), (0., 0., .42)))
    for k in range(n):
        following = (k + 1) % n
        faces.append((bottom, following, k))
        tones.append("TrouserHem")
        for row in range(len(PROFILE) - 1):
            a,b = row*n+k,row*n+following
            c,d = b+n,a+n
            if (k+row) % 2:
                faces.extend(((a,b,d),(b,c,d)))
            else:
                faces.extend(((a,b,c),(a,c,d)))
            tones.extend((shade(row,k,False),shade(row,k,True)))
        last = (len(PROFILE)-1)*n
        faces.append((last+k,last+following,top))
        tones.append("TrouserCloth")

    mesh = bpy.data.meshes.new(NAME)
    mesh.from_pydata(vertices,[],faces)
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid farmer trouser leg topology")
    mesh.update()
    obj = bpy.data.objects.new(NAME,mesh)
    bpy.context.collection.objects.link(obj)
    by_color = {}
    for tone in dict.fromkeys(tones):
        by_color[tone] = len(mesh.materials)
        mesh.materials.append(matte(tone))
    for poly, tone in zip(mesh.polygons,tones,strict=True):
        poly.material_index = by_color[tone]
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
        raise RuntimeError(f"Farmer trouser leg GLB export failed: {output}")
    print(f"VAC_FARMER_TROUSER_LEG_EXPORT {output}",flush=True)


if __name__ == "__main__":
    main()
