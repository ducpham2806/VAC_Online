"""Build the standalone VAC P2 HTX low-poly terracotta roof.

blender -b --python-exit-code 1 --python build_htx_clay_roof.py -- OUTPUT.glb

This is only the slab from farm.gd _htx_stall, with Blender -Y/Godot +Z
at the front. Grounded art pivot, no baked pitch: a future scene that
keeps the legacy rotation should rotate about the old box center, i.e.
place this mesh at local (0,-.065,0) under the rotated center pivot.
"""

from pathlib import Path
import sys

import bpy


NAME = "HtxClayRoof"
X_HALF, D_HALF = .745, .61
D_KNOTS = (-1., -.52, -.035, .505, 1.)
HEIGHT = .13
PAN_COUNT = 8
PALETTE = {
    "ClayUnderside": "8E4634",
    "ClayEave": "A04C36",
    "ClayBevel": "B86446",
    "ClayMid": "AE573D",
    "ClaySun": "BA6345",
    "ClayShade": "A8543C",
    "ClayValley": "A05239",
}


def make_material(name):
    code = PALETTE[name]
    channel = [int(code[i:i + 2], 16) / 255. for i in (0, 2, 4)]
    rgb = tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in channel)
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*rgb, 1.)
    material.use_nodes = True
    shader = material.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = material.diffuse_color
    shader.inputs["Roughness"].default_value = .94
    return material


def pans():
    # Height profile along the width: continuous crowns and shallow open
    # valleys formed by shared vertices, not eight resting loose tiles.
    knots = [(-1., .003)]
    step = 2. / PAN_COUNT
    for index in range(PAN_COUNT):
        center = -1. + (index + .5) * step
        knots.append((center, 0.))
        if index < PAN_COUNT - 1:
            valley = center + .5 * step
            knots.extend(((valley - .14 * step, .004),
                          (valley, .012),
                          (valley + .14 * step, .004)))
    knots.append((1., .003))
    return knots


def make():
    profile = pans()
    nx, nd = len(profile), len(D_KNOTS)
    perimeter = (
        [(i, 0) for i in range(nx)] + [(nx - 1, j) for j in range(1, nd)]
        + [(i, nd - 1) for i in range(nx - 2, -1, -1)] + [(0, j) for j in range(nd - 2, 0, -1)]
    )
    vertices, faces, swatches = [], [], []

    def vertex(x, y, z):
        vertices.append((x, y, z))
        return len(vertices) - 1

    def tri(a, b, c, tone):
        faces.append((a, b, c))
        swatches.append(tone)

    def quad(a, b, c, d, tone):
        tri(a, b, c, tone)
        tri(a, c, d, tone)

    # Bottom remains flat. The two narrow bevels round the exposed eaves
    # while preserving the exact envelope at the full-span shoulder.
    rings = [
        [vertex(profile[i][0] * x, D_KNOTS[j] * d, z) for i, j in perimeter]
        for x, d, z in (
            (X_HALF - .011, D_HALF - .011, 0.),
            (X_HALF, D_HALF, .011),
            (X_HALF, D_HALF, .115),
        )
    ]
    top = {
        (i, j): vertex(t * (X_HALF - .013), d * (D_HALF - .014), HEIGHT - drop)
        for i, (t, drop) in enumerate(profile) for j, d in enumerate(D_KNOTS)
    }
    rings.append([top[k] for k in perimeter])
    floor = vertex(0., 0., 0.)
    num = len(perimeter)
    for k in range(num):
        after = (k + 1) % num
        tri(floor, rings[0][after], rings[0][k], "ClayUnderside")
        for r, tone in enumerate(("ClayUnderside", "ClayEave", "ClayBevel")):
            quad(rings[r][k], rings[r][after], rings[r + 1][after], rings[r + 1][k], tone)

    for i in range(nx - 1):
        valley = profile[i][1] == .012 or profile[i + 1][1] == .012
        for j in range(nd - 1):
            # Tile-course bands remain tonal only; they introduce no cracks
            # or double surfaces, and all surfaces grow from the same relief.
            if valley:
                color = "ClayValley"
            elif j == 2:
                color = "ClayShade" if i % 4 < 2 else "ClayMid"
            else:
                color = ("ClayMid", "ClaySun", "ClayMid", "ClayShade")[(i // 4 + j // 2) % 4]
            quad(top[i, j], top[i + 1, j], top[i + 1, j + 1], top[i, j + 1], color)

    mesh = bpy.data.meshes.new(NAME)
    mesh.from_pydata(vertices, [], faces)
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid HTX roof topology")
    mesh.update()
    obj = bpy.data.objects.new(NAME, mesh)
    bpy.context.collection.objects.link(obj)
    materials = {}
    for tone in dict.fromkeys(swatches):
        materials[tone] = len(mesh.materials)
        mesh.materials.append(make_material(tone))
    for poly, tone in zip(mesh.polygons, swatches, strict=True):
        poly.material_index = materials[tone]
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
        raise RuntimeError(f"HTX clay roof export failed: {output}")
    print(f"VAC_HTX_CLAY_ROOF_EXPORT {output}", flush=True)


if __name__ == "__main__":
    main()
