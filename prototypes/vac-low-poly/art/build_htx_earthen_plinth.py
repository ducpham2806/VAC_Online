"""Build the freestanding warm earthen plinth of the VAC P2 HTX stall.

blender -b --python-exit-code 1 --python build_htx_earthen_plinth.py -- OUTPUT.glb

Visual replacement candidate for only the farm.gd _htx_stall base.
The grounded pivot and entire level support plane are preserved. No mount.
"""

from pathlib import Path
import sys

import bpy


NAME = "HtxEarthenPlinth"
HALF_WIDTH, HALF_DEPTH, TOP = .68, .57, .12
PALETTE = {
    "EarthFoot": "85503B",
    "EarthShade": "92533C",
    "EarthOchre": "9A573F",
    "EarthBody": "A15C43",
    "EarthShoulder": "AA654A",
    "EarthWarm": "AE684C",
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


def outline(x, d, cut):
    # Counterclockwise in Blender XY, with the front at -Y (+Z in Godot).
    # Breakpoints give the bevel broad earthen color facets without bumps.
    return ((-x + cut, -d), (-.36 * x, -d), (.28 * x, -d), (.71 * x, -d), (x - cut, -d),
            (x, -d + cut), (x, -.32 * d), (x, .34 * d), (x, d - cut),
            (x - cut, d), (.55 * x, d), (-.51 * x, d), (-x + cut, d),
            (-x, d - cut), (-x, .33 * d), (-x, -.31 * d), (-x, -d + cut))


def color(ring, sector, second):
    if ring == 0:
        return "EarthFoot"
    if ring == 1:
        if sector in (4, 8, 12, 16):
            return "EarthShade"
        return "EarthOchre" if sector in (0, 6, 11, 14) and second else "EarthBody"
    if ring == 2:
        if sector in (1, 5, 10, 15) and not second:
            return "EarthWarm"
        return "EarthOchre" if sector in (4, 8, 12, 16) else "EarthShoulder"
    if sector in (0, 1, 6, 13) and not second:
        return "EarthShoulder"
    return "EarthBody"


def make():
    # Outer shoulder preserves the exact plan. Five coplanar support areas
    # at the four post feet and in the middle remain clear; even the tonal
    # upper rim is at TOP, not raised above the broad support face.
    profile = (
        (.014, .014, .049, 0.),
        (0., 0., .043, .012),
        (0., 0., .048, .090),
        (.025, .026, .051, TOP),
        (.089, .087, .044, TOP),
    )
    vertices = [(x, d, h) for dx, dz, cut, h in profile
                for x, d in outline(HALF_WIDTH - dx, HALF_DEPTH - dz, cut)]
    count = len(outline(HALF_WIDTH, HALF_DEPTH, .05))
    floor, ceiling = len(vertices), len(vertices) + 1
    vertices.extend(((0., 0., 0.), (0., 0., TOP)))
    faces, tones = [], []
    for sector in range(count):
        next_sector = (sector + 1) % count
        faces.append((floor, next_sector, sector))
        tones.append("EarthFoot")
        for ring in range(len(profile) - 1):
            a, b = ring * count + sector, ring * count + next_sector
            faces.extend(((a, b, b + count), (a, b + count, a + count)))
            tones.extend((color(ring, sector, False), color(ring, sector, True)))
        top_row = (len(profile) - 1) * count
        faces.append((top_row + sector, top_row + next_sector, ceiling))
        tones.append("EarthBody")
    mesh = bpy.data.meshes.new(NAME)
    mesh.from_pydata(vertices, [], faces)
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid HTX earthen plinth topology")
    mesh.update()
    obj = bpy.data.objects.new(NAME, mesh)
    bpy.context.collection.objects.link(obj)
    idx = {}
    for tone in dict.fromkeys(tones):
        idx[tone] = len(mesh.materials)
        mesh.materials.append(matte(tone))
    for poly, tone in zip(mesh.polygons, tones, strict=True):
        poly.material_index = idx[tone]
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
        raise RuntimeError(f"HTX earthen plinth GLB export failed: {output}")
    print(f"VAC_HTX_EARTHEN_PLINTH_EXPORT {output}", flush=True)


if __name__ == "__main__":
    main()
