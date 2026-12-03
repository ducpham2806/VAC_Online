"""Build the VAC P2 standalone Trứng Gà Ta clutch: two matte closed shells.

blender --background --python-exit-code 1 --python build_egg_clutch.py -- OUTPUT_DIR
The shared pivot is centred in plan at the lowest point; Godot Y is up.
"""

import math
from pathlib import Path
import sys

import bpy
from mathutils import Euler, Vector


# Broad, blunt end below; the upper half tapers to a narrower rounded tip.
PROFILE = (
    (.020, .265), (.071, .507), (.162, .754),
    (.287, .930), (.416, 1.000), (.549, .931),
    (.691, .775), (.821, .567), (.928, .350),
    (.977, .172),
)
SIDES = 12


def shell(center_xy, height, radius_x, radius_y, tilt, phase):
    basis = Euler(tilt).to_matrix()
    local = [Vector((0, 0, -height / 2))]
    for fraction, radius in PROFILE:
        for k in range(SIDES):
            angle = phase + math.tau * k / SIDES
            local.append(Vector((radius_x * radius * math.cos(angle),
                                 radius_y * radius * math.sin(angle),
                                 (fraction - .5) * height)))
    local.append(Vector((0, 0, height / 2)))
    posed = [basis @ point for point in local]
    floor = min(point.z for point in posed)
    offset = Vector((*center_xy, -floor))
    vertices = [point + offset for point in posed]

    faces = []
    for k in range(SIDES):
        neighbor = (k + 1) % SIDES
        faces.append((0, 1 + neighbor, 1 + k))
        for i in range(len(PROFILE) - 1):
            row = 1 + i * SIDES
            faces.append((row + k, row + neighbor, row + SIDES + neighbor, row + SIDES + k))
        last = 1 + (len(PROFILE) - 1) * SIDES
        faces.append((last + k, last + neighbor, len(vertices) - 1))
    return vertices, faces


def matte(name, code):
    srgb = [int(code[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    rgb = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in srgb]
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Roughness"].default_value = .87
    return mat


def make_clutch():
    # Warm cream and pale straw match the independently visible shells in CoopArt.
    art = (
        ("VoKem", "F4E4BF", (-.122, -.018), .282, .105, .101, (.11, -.23, .09), .04),
        ("VoVangNhat", "EBCFA3", (.119, .037), .260, .097, .091, (-.085, .29, -.12), .17),
    )
    vertices, faces, slots = [], [], []
    for index, (_, _, center, h, rx, ry, tilt, phase) in enumerate(art):
        shape, polygons = shell(center, h, rx, ry, tilt, phase)
        start = len(vertices)
        vertices.extend(shape)
        faces.extend(tuple(start + vertex for vertex in face) for face in polygons)
        slots.extend([index] * len(polygons))
    pivot = Vector(tuple((max(v[i] for v in vertices) + min(v[i] for v in vertices)) / 2
                         for i in (0, 1)) + (min(v.z for v in vertices),))
    mesh = bpy.data.meshes.new("TrungGaTa_CumHai")
    mesh.from_pydata([vertex - pivot for vertex in vertices], [], faces)
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid egg shell mesh")
    mesh.update()
    for name, code, *_ in art:
        mesh.materials.append(matte(name, code))
    for polygon, slot in zip(mesh.polygons, slots, strict=True):
        polygon.material_index = slot
    obj = bpy.data.objects.new("TrungGaTa_CumHai", mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def main():
    if "--" not in sys.argv or len(sys.argv[sys.argv.index("--") + 1:]) != 1:
        raise SystemExit("Usage after --: OUTPUT_DIR")
    target = Path(sys.argv[-1]).resolve()
    target.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj = make_clutch()
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    output = target / "egg_clutch.glb"
    result = bpy.ops.export_scene.gltf(filepath=str(output), export_format="GLB",
                                      use_selection=True, export_yup=True,
                                      export_cameras=False, export_lights=False)
    if "FINISHED" not in result or not output.is_file():
        raise RuntimeError(f"Clutch GLB export failed: {output}")
    print(f"VAC_EGG_CLUTCH_EXPORT {output}", flush=True)


if __name__ == "__main__":
    main()
