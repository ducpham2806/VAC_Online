"""Build the VAC P2 full-square mesh for the grass and earth diorama cutaway.

blender -b --python-exit-code 1 --python build_farm_grass_foundation.py -- OUTPUT.glb

Merges the *appearance* of the three foundation layers in farm.gd _make_farm.
The local bottom is Y=0; translating to the old bottom Y=-1.02 would preserve
the world top Y=.14. This file does not modify that scene or its interactions.
"""

from pathlib import Path
import sys

import bpy


NAME = "FarmGrassFoundation"
HALF = 6.4
XS = (-1., -.78, -.53, -.24, .04, .31, .57, .82, 1.)
DS = (-1., -.83, -.61, -.37, -.08, .24, .53, .78, 1.)
PALETTE = {
    "EarthBase": "7E4834",
    "EarthBaseLight": "8B503A",
    "EarthDark": "8C513D",
    "EarthBaseOchre": "96563E",
    "EarthCore": "A15C43",
    "EarthWarm": "A35F45",
    "EarthGold": "A96449",
    "GrassEdge": "77814A",
    "GrassField": "899154",
    "GrassWarm": "8D9455",
    "GrassShadow": "858D51",
}


def material_for(name):
    code = PALETTE[name]
    srgb = (int(code[i:i + 2], 16) / 255. for i in (0, 2, 4))
    rgb = tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in srgb)
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1.)
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Roughness"].default_value = .97
    return mat


def side_tone(level, i, second):
    if level == 0:
        return "EarthBase"
    if level == 1:
        return "EarthBaseLight" if i % 7 in (1, 2, 5, 6) else "EarthBase"
    if level == 2:
        return "EarthDark" if (i + second) % 8 in (2, 3, 7) else "EarthBaseOchre"
    if level == 3:
        return "EarthBaseOchre" if (i * 5 + second) % 9 in (2, 3) else "EarthCore"
    if level == 4:
        return "EarthWarm" if (i + second * 3) % 8 in (1, 2, 4) else "EarthCore"
    if level == 5:
        return "EarthGold" if (i + second * 2) % 11 in (2, 3, 4) else "EarthWarm"
    return "GrassField" if (i + second * 2) % 8 in (0, 4, 7) else "GrassEdge"


def top_tones(i, j):
    # Broad, subdued olive patches in a surface that remains physically flat.
    key = (2 * (i // 2) + 3 * (j // 2) + i * j) % 13
    if key in (1, 4):
        return "GrassWarm", "GrassField"
    if key in (2, 5, 12):
        return "GrassField", "GrassShadow"
    if key in (6, 9):
        return "GrassWarm", "GrassWarm"
    return "GrassField", "GrassField"


def make():
    nx, nd = len(XS), len(DS)
    perimeter = (
        [(i, 0) for i in range(nx)] + [(nx - 1, j) for j in range(1, nd)]
        + [(i, nd - 1) for i in range(nx - 2, -1, -1)] + [(0, j) for j in range(nd - 2, 0, -1)]
    )
    vertices, faces, tones = [], [], []

    def vertex(x, d, h):
        vertices.append((x, d, h))
        return len(vertices) - 1

    def tri(a, b, c, tone):
        faces.append((a, b, c))
        tones.append(tone)

    # The legacy grass overlap occupies just one layer in the joined mesh.
    # No bevel is allowed across the top: four exact square corners remain.
    lower = ((.008, 0.), (0., .028), (.003, .12), (.005, .335),
             (.009, .603), (.004, .837), (0., 1.06))
    rings = []
    for level, (bevel, y) in enumerate(lower):
        row = []
        for k, (i, j) in enumerate(perimeter):
            offset = .072 * (((k * 73 + level * 19) % 29) / 28. - .5) if 3 <= level <= 5 else 0.
            row.append(vertex(XS[i] * (HALF - bevel), DS[j] * (HALF - bevel), y + offset))
        rings.append(row)
    top = {(i, j): vertex(XS[i] * HALF, DS[j] * HALF, 1.16)
           for i in range(nx) for j in range(nd)}
    rings.append([top[key] for key in perimeter])
    foot = vertex(0., 0., 0.)

    for k in range(len(perimeter)):
        after = (k + 1) % len(perimeter)
        tri(foot, rings[0][after], rings[0][k], "EarthBase")
        for level in range(len(rings) - 1):
            a, b = rings[level][k], rings[level][after]
            c, d = rings[level+1][after], rings[level+1][k]
            first, second = side_tone(level, k, 0), side_tone(level, k, 1)
            if (k + level) % 2:
                tri(a, b, d, first)
                tri(b, c, d, second)
            else:
                tri(a, b, c, first)
                tri(a, c, d, second)
    for i in range(nx - 1):
        for j in range(nd - 1):
            a, b, c, d = top[i, j], top[i+1, j], top[i+1, j+1], top[i, j+1]
            first, second = top_tones(i, j)
            if (i + j) % 2:
                tri(a, b, d, first)
                tri(b, c, d, second)
            else:
                tri(a, b, c, first)
                tri(a, c, d, second)

    mesh = bpy.data.meshes.new(NAME)
    mesh.from_pydata(vertices, [], faces)
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid diorama foundation geometry")
    mesh.update()
    obj = bpy.data.objects.new(NAME, mesh)
    bpy.context.collection.objects.link(obj)
    indices = {}
    for tone in dict.fromkeys(tones):
        indices[tone] = len(mesh.materials)
        mesh.materials.append(material_for(tone))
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
        raise RuntimeError(f"Farm grass foundation export failed: {output}")
    print(f"VAC_FARM_GRASS_FOUNDATION_EXPORT {output}", flush=True)


if __name__ == "__main__":
    main()
