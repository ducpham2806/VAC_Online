"""Build the VAC P2 HTX bamboo countertop as a freestanding art asset.

blender -b --python-exit-code 1 --python build_htx_bamboo_counter.py -- OUTPUT.glb

Only the slab of farm.gd's _htx_stall. Blender -Y is the stall's front;
the exported Godot +Z face points the same way. No scene placement.
"""

from pathlib import Path
import sys

import bpy


NAME = "HtxBambooCounter"
X_HALF, D_HALF = .625, .205
# Three longitudinal bamboo strips. Both seams are kept narrow,
# with a shallow valley in each seam, cut into the same topological shell.
XS = (-1., -.79, -.39, -.04, .35, .74, 1.)
DS = (-1., -.367, -.346, -.324, .306, .328, .349, 1.)
TOP_RECESS = {2: .0016, 5: .0012}
PALETTE = {
    "BambooEnd": "835439",
    "BambooFront": "9D683F",
    "BambooLip": "B47A48",
    "BambooHoney": "C18A53",
    "BambooOchre": "B6814E",
    "BambooAmber": "BF8955",
    "BambooSeam": "A97244",
}


def matte(name):
    hexrgb = PALETTE[name]
    srgb = (int(hexrgb[i:i + 2], 16) / 255 for i in (0, 2, 4))
    rgb = tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in srgb)
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*rgb, 1.)
    material.use_nodes = True
    shader = material.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = material.diffuse_color
    shader.inputs["Roughness"].default_value = .94
    return material


def make():
    nx, nd = len(XS), len(DS)
    # Perimeter is counterclockwise in Blender XY; no coincident internal
    # boards. All three plank tops, rim and sides share boundary vertices.
    perimeter = (
        [(i, 0) for i in range(nx)]
        + [(nx - 1, j) for j in range(1, nd)]
        + [(i, nd - 1) for i in range(nx - 2, -1, -1)]
        + [(0, j) for j in range(nd - 2, 0, -1)]
    )
    vertices, faces, swatches = [], [], []

    def add_vertex(x, d, z):
        vertices.append((x, d, z))
        return len(vertices) - 1

    def tri(a, b, c, color):
        faces.append((a, b, c))
        swatches.append(color)

    def quad(a, b, c, d, color):
        tri(a, b, c, color)
        tri(a, c, d, color)

    rings = [
        [add_vertex(XS[i] * sx, DS[j] * sd, h) for i, j in perimeter]
        for sx, sd, h in (
            (X_HALF - .015, D_HALF - .012, 0.),
            (X_HALF, D_HALF, .015),
            (X_HALF, D_HALF, .122),
        )
    ]
    roof = {
        (i, j): add_vertex(XS[i] * (X_HALF - .017), DS[j] * (D_HALF - .017),
                           .14 - TOP_RECESS.get(j, 0.))
        for i in range(nx) for j in range(nd)
    }
    rings.append([roof[key] for key in perimeter])
    colors = (
        "BambooHoney", "BambooLip", "BambooSeam", "BambooOchre",
        "BambooSeam", "BambooLip", "BambooAmber",
    )
    bottom_center = add_vertex(0, 0, 0)
    for k, (i, j) in enumerate(perimeter):
        k2 = (k + 1) % len(perimeter)
        i2, j2 = perimeter[k2]
        endgrain = i == i2
        tri(bottom_center, rings[0][k2], rings[0][k], "BambooEnd")
        for row in range(3):
            if row == 0:
                tone = "BambooEnd"
            elif row == 1:
                tone = "BambooEnd" if endgrain else "BambooFront"
            else:
                tone = colors[min(j, j2)] if endgrain else "BambooLip"
            quad(rings[row][k], rings[row][k2], rings[row + 1][k2], rings[row + 1][k], tone)
    for i in range(nx - 1):
        for j in range(nd - 1):
            quad(roof[i, j], roof[i + 1, j], roof[i + 1, j + 1], roof[i, j + 1], colors[j])

    mesh = bpy.data.meshes.new(NAME)
    mesh.from_pydata(vertices, [], faces)
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid HTX counter topology")
    mesh.update()
    obj = bpy.data.objects.new(NAME, mesh)
    bpy.context.collection.objects.link(obj)
    indices = {}
    for name in dict.fromkeys(swatches):
        indices[name] = len(mesh.materials)
        mesh.materials.append(matte(name))
    for polygon, tone in zip(mesh.polygons, swatches, strict=True):
        polygon.material_index = indices[tone]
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
        raise RuntimeError(f"HTX counter GLB export failed: {output}")
    print(f"VAC_HTX_COUNTER_EXPORT {output}", flush=True)


if __name__ == "__main__":
    main()
