"""Build the standalone VAC P2 low-poly rice plot soil slab.

blender -b --python-exit-code 1 --python build_rice_plot_earth.py -- OUTPUT.glb

Replaces only the visual earthen box of farm.gd _rice_plot, if mounted
in future. The 28 planting anchors and their clearances are unchanged.
Plants, water, interaction and surrounding farm are not authored here.
"""

from pathlib import Path
import sys

import bpy


NAME = "RicePlotEarth"
X_HALF, D_HALF, TOP = .99, 1.625, .09
XS = (-1., -.955, -.55, -.17, .19, .53, .955, 1.)
DS = (-1., -.95, -.79, -.56, -.25, .04, .33, .61, .79, .95, 1.)
PALETTE = {
    "SoilFoot": "653E31",
    "SoilSide": "754634",
    "SoilRim": "8A5840",
    "SoilRimWarm": "905C43",
    "SoilBed": "80503B",
    "SoilBedWarm": "84533C",
    "SoilBedShade": "7C4E3A",
}


def matte(name):
    hexrgb = PALETTE[name]
    srgb = (int(hexrgb[i:i + 2], 16) / 255. for i in (0, 2, 4))
    rgb = tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in srgb)
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*rgb, 1.)
    material.use_nodes = True
    shader = material.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = material.diffuse_color
    shader.inputs["Roughness"].default_value = .97
    return material


def make():
    nx, nd = len(XS), len(DS)
    perimeter = (
        [(i, 0) for i in range(nx)] + [(nx - 1, j) for j in range(1, nd)]
        + [(i, nd - 1) for i in range(nx - 2, -1, -1)] + [(0, j) for j in range(nd - 2, 0, -1)]
    )
    vertices, faces, swatches = [], [], []

    def vertex(i, j, sx, sd, h, cut):
        x, d = XS[i] * sx, DS[j] * sd
        if i in (0, nx - 1) and j in (0, nd - 1):
            x -= XS[i] * cut
            d -= DS[j] * cut
        vertices.append((x, d, h))
        return len(vertices) - 1

    def tri(a, b, c, name):
        faces.append((a, b, c))
        swatches.append(name)

    rings = [
        [vertex(i, j, x, d, h, cut) for i, j in perimeter]
        for x, d, h, cut in (
            (X_HALF - .018, D_HALF - .021, 0., .018),
            (X_HALF, D_HALF, .015, .023),
            (X_HALF, D_HALF, .057, .026),
        )
    ]
    top = {(i, j): vertex(i, j, X_HALF - .040, D_HALF - .046, TOP, .025)
           for i in range(nx) for j in range(nd)}
    rings.append([top[key] for key in perimeter])
    foot = len(vertices)
    vertices.append((0., 0., 0.))
    for k in range(len(perimeter)):
        follow = (k + 1) % len(perimeter)
        tri(foot, rings[0][follow], rings[0][k], "SoilFoot")
        shades = (
            ("SoilFoot", "SoilFoot"),
            ("SoilSide", "SoilRim" if k % 7 in (1, 5) else "SoilSide"),
            ("SoilRimWarm" if k % 8 in (1, 2, 6) else "SoilRim",
             "SoilRim" if k % 9 in (1, 4, 6) else "SoilRimWarm"),
        )
        for r, (first, second) in enumerate(shades):
            a, b = rings[r][k], rings[r][follow]
            c, d = rings[r + 1][follow], rings[r + 1][k]
            tri(a, b, c, first)
            tri(a, c, d, second)

    # Gentle mottling comes from the palette only. The entire top stays
    # planar at Y=.09 in Godot; no ridges cut into planted anchor space.
    pattern = ("SoilBed", "SoilBedWarm", "SoilBed", "SoilBedShade", "SoilBed")
    for i in range(nx - 1):
        for j in range(nd - 1):
            a, b, c, d = top[i, j], top[i + 1, j], top[i + 1, j + 1], top[i, j + 1]
            n = (i * 11 + j * 7 + i * j * 3) % len(pattern)
            first, second = pattern[n], pattern[(n * 3 + 2) % len(pattern)]
            if (i + j) % 2:
                tri(a, b, d, first)
                tri(b, c, d, second)
            else:
                tri(a, b, c, first)
                tri(a, c, d, second)

    mesh = bpy.data.meshes.new(NAME)
    mesh.from_pydata(vertices, [], faces)
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid rice plot soil topology")
    mesh.update()
    obj = bpy.data.objects.new(NAME, mesh)
    bpy.context.collection.objects.link(obj)
    material_index = {}
    for name in dict.fromkeys(swatches):
        material_index[name] = len(mesh.materials)
        mesh.materials.append(matte(name))
    for polygon, name in zip(mesh.polygons, swatches, strict=True):
        polygon.material_index = material_index[name]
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
        raise RuntimeError(f"Rice plot soil export failed: {output}")
    print(f"VAC_RICE_PLOT_EARTH_EXPORT {output}", flush=True)


if __name__ == "__main__":
    main()
