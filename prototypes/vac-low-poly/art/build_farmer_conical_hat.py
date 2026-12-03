"""Build the freestanding, hollow Vietnamese nón lá for VAC P2.

blender -b --python-exit-code 1 --python build_farmer_conical_hat.py -- OUTPUT.glb

The separate hat preserves the footprint of the farm.gd _farmer cone.
It is exported upright with the brim at Y=0, not mounted or tilted.
"""

import math
from pathlib import Path
import sys

import bpy


NAME = "FarmerConicalHat"
SIDES = 24
# Profile runs down the outside, rolls over the continuous brim, then
# follows the inside upward to the cavity's crown. There is no base disc.
PROFILE = (
    (.025, .321),
    (.087, .268), (.092, .262),
    (.190, .169), (.196, .163),
    (.275, .083), (.282, .077),
    (.360, .009), (.356, .000), (.342, .003),
    (.281, .062), (.176, .161), (.034, .298),
)
APEX_OUTER, APEX_INNER = .340, .315
PALETTE = {
    "StrawPale": "EACB92",
    "StrawHoney": "E6C184",
    "StrawWarm": "DFB77B",
    "StrawStitch": "D7AE72",
    "StrawBrim": "DCAE72",
    "InnerStraw": "C69B64",
    "InnerStrawLight": "D0A770",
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


def swatch(row, sector, second):
    if row in (1, 3, 5):
        return "StrawWarm" if ((sector + row) % 5 == 1 and second) else "StrawStitch"
    if row in (7, 8):
        return "StrawBrim"
    if row >= 9:
        return "InnerStrawLight" if (sector + 3 * row) % 10 in (2, 3, 4) else "InnerStraw"
    if (sector + row) % 12 in (0, 1, 8):
        return "StrawPale"
    if (sector + 2 * row) % 11 in (5, 6) and second:
        return "StrawWarm"
    return "StrawHoney"


def make():
    vertices = []
    for radius, height in PROFILE:
        for sector in range(SIDES):
            angle = math.tau * sector / SIDES
            vertices.append((radius * math.cos(angle), radius * math.sin(angle), height))
    top, inner = len(vertices), len(vertices) + 1
    vertices.extend(((0., 0., APEX_OUTER), (0., 0., APEX_INNER)))
    faces, tones = [], []
    for sector in range(SIDES):
        next_sector = (sector + 1) % SIDES
        faces.append((top, sector, next_sector))
        tones.append("StrawHoney" if sector % 9 else "StrawPale")
        for row in range(len(PROFILE) - 1):
            a, b = row * SIDES + sector, row * SIDES + next_sector
            faces.extend(((a, a + SIDES, b + SIDES), (a, b + SIDES, b)))
            tones.extend((swatch(row, sector, False), swatch(row, sector, True)))
        k = (len(PROFILE) - 1) * SIDES
        faces.append((inner, k + next_sector, k + sector))
        tones.append("InnerStraw")

    mesh = bpy.data.meshes.new(NAME)
    mesh.from_pydata(vertices, [], faces)
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid nón lá geometry")
    mesh.update()
    obj = bpy.data.objects.new(NAME, mesh)
    bpy.context.collection.objects.link(obj)
    mat_indices = {}
    for tone in dict.fromkeys(tones):
        mat_indices[tone] = len(mesh.materials)
        mesh.materials.append(matte(tone))
    for poly, tone in zip(mesh.polygons, tones, strict=True):
        poly.material_index = mat_indices[tone]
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
        raise RuntimeError(f"Nón lá GLB export failed: {output}")
    print(f"VAC_FARMER_CONICAL_HAT_EXPORT {output}", flush=True)


if __name__ == "__main__":
    main()
