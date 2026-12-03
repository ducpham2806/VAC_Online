"""Build the standalone VAC P2 farmer's terracotta work tunic.

blender -b --python-exit-code 1 --python build_farmer_work_shirt.py -- OUTPUT.glb

Torso only, for the appearance of the central _farmer block. The slim
front placket faces Godot +Z. No actor, arms, rig, or scene placement.
"""

import math
from pathlib import Path
import sys

import bpy


NAME = "FarmerWorkShirt"
COUNT = 24
ANGLES = sorted([math.tau * k / COUNT for k in range(COUNT)] + [.018, math.tau - .018])
PALETTE = {
    "ShirtTerracotta": "A55340",
    "ShirtShade": "964A39",
    "ShirtWarm": "AC5A46",
    "ShirtFaded": "B06149",
    "ShirtHem": "994D3B",
    "ShirtPlacket": "98503C",
    "ShirtCollar": "B9694E",
    "ShirtNeckShadow": "723B30",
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
    shader.inputs["Roughness"].default_value = .96
    return mat


def outline(a, wx, dz, h, gather=0., shift=0., exponent=.78, exact_front=False):
    sa, ca = math.sin(a), math.cos(a)
    x = math.copysign(abs(sa) ** exponent, sa) * wx
    r = math.copysign(abs(ca) ** exponent, ca)
    if exact_front and abs(sa) < .02 and ca > 0:
        r = 1.
    d = -r * dz - shift
    if a == 0.:
        d += gather
    return x, d, h


def make():
    n = len(ANGLES)
    vertices, faces, tones = [], [], []
    # Slightly flared hem, tapered midsection, broad folded shoulder.
    # Both front and back and both shoulders reach the legacy extrema.
    body = ((.222, .144, .000), (.227, .150, .019),
            (.219, .152, .104), (.237, .170, .255), (.260, .175, .383))
    for k, (x, d, h) in enumerate(body):
        for angle in ANGLES:
            side = abs(math.sin(angle))
            fold = .003 * math.sin(4 * angle) * side if 2 <= k <= 4 else 0.
            vertices.append(outline(angle, x, d, h + fold, .0018 if k > 0 else 0., exact_front=k == 4))
    for angle in ANGLES:
        side = abs(math.sin(angle))
        front = max(0., math.cos(angle))
        vertices.append(outline(angle, .240, .144, .485 + .020 * side - .008 * front,
                                .0018))
    # The outer and inner collar lips roll into a closed, depressed neckline.
    # Lower at the front center for a work-tunic V; no separate collar mesh.
    for x, d, h in ((.102, .088, .52), (.080, .068, .516), (.063, .053, .454)):
        for angle in ANGLES:
            away = min(angle, math.tau - angle)
            front = max(0., 1. - away / .85)
            vertices.append(outline(angle, x, d, h - (.047 if h > .5 else .007) * front,
                                    shift=.012, exponent=1.))
    back, neckline_floor = len(vertices), len(vertices) + 1
    vertices.extend(((0., 0., 0.), (0., -.013, .438)))

    sides = ("ShirtTerracotta", "ShirtTerracotta", "ShirtWarm", "ShirtTerracotta",
             "ShirtShade", "ShirtTerracotta", "ShirtFaded")
    for k in range(n):
        after = (k + 1) % n
        faces.append((back, after, k))
        tones.append("ShirtHem")
        for row in range(8):
            a, b = row * n + k, row * n + after
            c, d = (row + 1) * n + after, (row + 1) * n + k
            if row == 0:
                shade = "ShirtHem"
            elif 1 <= row <= 5 and k in (0, n - 1):
                shade = "ShirtPlacket"
            elif row == 6:
                shade = "ShirtCollar"
            elif row == 7:
                shade = "ShirtNeckShadow"
            else:
                shade = sides[(k // 2 + row // 2) % len(sides)]
            if (k + row) % 2:
                faces.extend(((a, b, d), (b, c, d)))
            else:
                faces.extend(((a, b, c), (a, c, d)))
            tones.extend((shade, shade))
        rim = 8 * n
        faces.append((rim + k, rim + after, neckline_floor))
        tones.append("ShirtNeckShadow")

    mesh = bpy.data.meshes.new(NAME)
    mesh.from_pydata(vertices, [], faces)
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid farmer work shirt topology")
    mesh.update()
    obj = bpy.data.objects.new(NAME, mesh)
    bpy.context.collection.objects.link(obj)
    indices = {}
    for tone in dict.fromkeys(tones):
        indices[tone] = len(mesh.materials)
        mesh.materials.append(matte(tone))
    for poly, tone in zip(mesh.polygons, tones, strict=True):
        poly.material_index = indices[tone]
    return obj


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if len(args) != 1 or Path(args[0]).suffix.lower() != ".glb":
        raise SystemExit("Usage after --: OUTPUT.glb")
    output = Path(args[0]).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj = make()
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    result = bpy.ops.export_scene.gltf(filepath=str(output), export_format="GLB",
                                        use_selection=True, export_yup=True,
                                        export_cameras=False, export_lights=False)
    if "FINISHED" not in result or not output.is_file():
        raise RuntimeError(f"Farmer work shirt GLB export failed: {output}")
    print(f"VAC_FARMER_WORK_SHIRT_EXPORT {output}", flush=True)


if __name__ == "__main__":
    main()
