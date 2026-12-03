"""Build the blank VAC P2 HTX stall fascia; no baked lettering.

blender -b --python-exit-code 1 --python build_htx_wood_fascia.py -- OUTPUT.glb

Only the DARK_WOOD backing from farm.gd _htx_stall. Blender -Y faces
Godot +Z. The isolated art pivot is grounded, not the old box center.
"""

from pathlib import Path
import sys

import bpy


NAME = "HtxWoodFascia"
X_HALF, H_HALF, D_HALF = .705, .09, .04
X_KNOTS = (-1., -.96, -.90, -.83, -.76, 0., .76, .83, .90, .96, 1.)
H_KNOTS = (-1., -.56, -.19, .12, .43, 1.)
PALETTE = {
    "WoodCore": "694931",
    "WoodHoneyEdge": "785438",
    "WoodCut": "60422E",
    "WoodBacking": "583D2B",
    "WoodEndGrain": "6D4C33",
    "WoodEndShadow": "66462E",
}


def make_material(name):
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
    nx, nh = len(X_KNOTS), len(H_KNOTS)
    perimeter = (
        [(i, 0) for i in range(nx)] + [(nx - 1, j) for j in range(1, nh)]
        + [(i, nh - 1) for i in range(nx - 2, -1, -1)] + [(0, j) for j in range(nh - 2, 0, -1)]
    )
    vertices, faces, swatches = [], [], []

    def vertex(x, h, d):
        vertices.append((x, -d, H_HALF + h))
        return len(vertices) - 1

    def tri(a, b, c, tone):
        faces.append((a, b, c))
        swatches.append(tone)

    def quad(a, b, c, d, tone):
        tri(a, b, c, tone)
        tri(a, c, d, tone)

    rings = [
        [vertex(X_KNOTS[i] * x, H_KNOTS[j] * h, d) for i, j in perimeter]
        for x, h, d in (
            (X_HALF - .008, H_HALF - .005, -D_HALF),
            (X_HALF, H_HALF, -D_HALF + .007),
            (X_HALF, H_HALF, D_HALF - .008),
        )
    ]
    grid = {
        (i, j): vertex(x * (X_HALF - .011), h * (H_HALF - .008), D_HALF)
        for i, x in enumerate(X_KNOTS) for j, h in enumerate(H_KNOTS)
    }
    rings.append([grid[p] for p in perimeter])
    back = vertex(0., 0., -D_HALF)
    for k, (i, h) in enumerate(perimeter):
        following = (k + 1) % len(perimeter)
        _, next_h = perimeter[following]
        tri(back, rings[0][following], rings[0][k], "WoodBacking")
        for row in range(3):
            if row == 0:
                tone = "WoodBacking"
            elif row == 1:
                tone = "WoodCut"
            else:
                tone = "WoodHoneyEdge" if next_h == h == nh - 1 else (
                    "WoodCut" if next_h == h == 0 else "WoodEndGrain")
            quad(rings[row][k], rings[row][following], rings[row + 1][following], rings[row + 1][k], tone)

    # Restrained color suggestion of cut wood grain, only near each end.
    # Every triangle of the label area is the same material and the front
    # surface itself is flat throughout, including the accents near the ends.
    grain = {
        (0, 1): (0, -1), (1, 1): (0, 0), (2, 1): (1, 0),
        (0, 3): (-1, 0), (1, 3): (0, 1),
        (9, 2): (-1, 0), (8, 2): (0, 0), (7, 2): (0, 1),
        (9, 4): (1, 0), (8, 4): (-1, 0),
    }
    tones = {-1: "WoodEndShadow", 0: "WoodCore", 1: "WoodEndGrain"}
    for i in range(nx - 1):
        for j in range(nh - 1):
            a, b, c, d = grid[i, j], grid[i + 1, j], grid[i + 1, j + 1], grid[i, j + 1]
            left, right = grain.get((i, j), (0, 0))
            tri(a, b, c, tones[left])
            tri(a, c, d, tones[right])

    mesh = bpy.data.meshes.new(NAME)
    mesh.from_pydata(vertices, [], faces)
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid HTX fascia topology")
    mesh.update()
    obj = bpy.data.objects.new(NAME, mesh)
    bpy.context.collection.objects.link(obj)
    material_index = {}
    for tone in dict.fromkeys(swatches):
        material_index[tone] = len(mesh.materials)
        mesh.materials.append(make_material(tone))
    for polygon, tone in zip(mesh.polygons, swatches, strict=True):
        polygon.material_index = material_index[tone]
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
        raise RuntimeError(f"HTX fascia GLB export failed: {output}")
    print(f"VAC_HTX_FASCIA_EXPORT {output}", flush=True)


if __name__ == "__main__":
    main()
