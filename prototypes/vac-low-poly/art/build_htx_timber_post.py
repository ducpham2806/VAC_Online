"""Build the standalone beveled VAC P2 HTX timber post.

blender -b --python-exit-code 1 --python build_htx_timber_post.py -- OUTPUT.glb

Only the four reused DARK_WOOD post visuals from farm.gd _htx_stall.
The centered base is grounded; no scene placement or support logic.
"""

from pathlib import Path
import sys

import bpy


NAME = "HtxTimberPost"
PALETTE = {
    "TimberDark": "694931",
    "TimberShade": "60432D",
    "TimberBevel": "765237",
    "TimberFoot": "62452F",
    "TimberHead": "6E4B32",
    "TimberEndGrain": "794F33",
}
# Height, outer half width, cut size. Recessed crosscuts near either end
# are part of the one post, without a separate plinth or external band.
PROFILE = (
    (0., .040, .005),
    (.009, .045, .006),
    (.073, .045, .006),
    (.083, .043, .005),
    (.093, .045, .0065),
    (1.084, .045, .006),
    (1.093, .0435, .005),
    (1.103, .045, .006),
    (1.171, .045, .006),
    (1.18, .040, .005),
)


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


def swatch(row, side):
    if row == 4:
        if side % 2:
            return "TimberBevel"
        return "TimberShade" if side in (2, 4) else "TimberDark"
    if row in (2, 5):
        return "TimberShade"
    if row in (3, 6):
        return "TimberBevel" if side % 2 else "TimberDark"
    if row >= 7:
        return "TimberHead" if row == 7 else "TimberBevel"
    return "TimberFoot"


def make():
    vertices = []
    for height, width, cut in PROFILE:
        corner = width - cut
        ring = ((-corner, -width), (corner, -width), (width, -corner), (width, corner),
                (corner, width), (-corner, width), (-width, corner), (-width, -corner))
        vertices.extend((x, y, height) for x, y in ring)
    bottom = len(vertices)
    vertices.append((0., 0., 0.))
    top = len(vertices)
    vertices.append((0., 0., 1.18))
    faces, tones = [], []
    for side in range(8):
        following = (side + 1) % 8
        faces.append((bottom, following, side))
        tones.append("TimberEndGrain")
        for row in range(len(PROFILE) - 1):
            a, b = row * 8 + side, row * 8 + following
            faces.extend(((a, b, b + 8), (a, b + 8, a + 8)))
            tones.extend((swatch(row, side),) * 2)
        upper = (len(PROFILE) - 1) * 8
        faces.append((upper + side, upper + following, top))
        tones.append("TimberEndGrain")

    mesh = bpy.data.meshes.new(NAME)
    mesh.from_pydata(vertices, [], faces)
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid HTX timber post topology")
    mesh.update()
    obj = bpy.data.objects.new(NAME, mesh)
    bpy.context.collection.objects.link(obj)
    idx = {}
    for tone in dict.fromkeys(tones):
        idx[tone] = len(mesh.materials)
        mesh.materials.append(matte(tone))
    for polygon, tone in zip(mesh.polygons, tones, strict=True):
        polygon.material_index = idx[tone]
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
        raise RuntimeError(f"HTX timber post GLB export failed: {output}")
    print(f"VAC_HTX_TIMBER_POST_EXPORT {output}", flush=True)


if __name__ == "__main__":
    main()
