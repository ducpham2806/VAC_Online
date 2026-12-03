"""Render an isolated HTX original-versus-GLB review, not a game screenshot.

blender -b -t 6 --python-exit-code 1 --python render_htx_plinth_comparison.py -- PLINTH.glb POST.glb ART_DIR OUTPUT_DIR

ART_DIR contains the prior counter, roof and fascia GLBs. Each group uses the
same local transforms from farm.gd; only the group offsets and framing are for
comparison. Blender's studio lighting and separate HTX text approximate Godot.
"""
import argparse
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector


SIZES = ((1280, 720), (844, 390))
VIEW = Vector((10, -13.5, 9.7))  # farm.gd CAMERA_OFFSET minus look-at, in Blender axes.


def asset_material(name, hex_color):
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    srgb = [int(hex_color[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    tint = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in srgb]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    shader = m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*tint, 1)
    shader.inputs["Roughness"].default_value = .94
    return m


def model_bounds(objects):
    return [
        obj.matrix_world @ Vector(corner)
        for obj in objects if obj.type == "MESH" for corner in obj.bound_box
    ]


def add_piece(label, origin, xyz, dims, material, path=None, pitch=0):
    # Source axes: Godot (X, Y, Z) -> Blender (X, -Z, Y). GLB bottoms are Z=0
    # after import; their original box replacements instead rotate around center.
    x, y, z = xyz
    width, height, depth = dims
    center = origin + Vector((x, -z, y))
    roll = Matrix.Rotation(pitch, 4, "X")
    if path is None:
        bpy.ops.mesh.primitive_cube_add(size=1, location=center, rotation=(pitch, 0, 0))
        obj = bpy.context.object
        obj.name = label
        obj.scale = (width, depth, height)
        obj.data.materials.append(material)
        bpy.context.view_layer.update()
        return model_bounds([obj])
    existing = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    pieces = [obj for obj in bpy.context.scene.objects if obj not in existing]
    if any(obj.type not in {"MESH", "EMPTY"} for obj in pieces):
        raise ValueError(f"{path.name}: expected a static mesh asset")
    pose = Matrix.Translation(center) @ roll @ Matrix.Translation(Vector((0, 0, -height / 2)))
    for obj in pieces:
        if obj.parent is None:
            obj.matrix_world = pose @ obj.matrix_world
    bpy.context.view_layer.update()
    points = model_bounds(pieces)
    if not points:
        raise ValueError(f"{path.name}: missing mesh geometry")
    return points


def add_stall(origin, files, tag):
    earth = asset_material("Source Earth", "A15C43")
    wood = asset_material("Source DarkWood", "694931")
    clay = asset_material("Source RoofClay", "AE573D")
    bamboo = asset_material("Source Bamboo", "BA854D")
    points = []

    def piece(name, xyz, dims, tint, pitch=0):
        path = files.get(name)
        points.extend(add_piece(f"{tag}-{name}", origin, xyz, dims, tint, path, pitch))

    piece("plinth", (0, .06, 0), (1.36, .12, 1.14), earth)
    for x in (-.56, .56):
        for z in (-.43, .43):
            piece("post", (x, .65, z), (.09, 1.18, .09), wood)
    piece("counter", (0, .60, .29), (1.25, .14, .41), bamboo)
    piece("roof", (0, 1.26, 0), (1.49, .13, 1.22), clay, .18)
    piece("fascia", (0, 1.13, .57), (1.41, .18, .08), wood)

    word = bpy.data.curves.new(f"{tag} HTX label approximation", "FONT")
    word.body, word.align_x, word.align_y = "HTX", "CENTER", "CENTER"
    word.size = 28 * .006  # Nominal size from farm.gd; Blender font is not Godot's.
    marker = bpy.data.objects.new(word.name, word)
    bpy.context.scene.collection.objects.link(marker)
    marker.location = origin + Vector((0, -.62, 1.135))
    marker.rotation_euler.x = math.pi / 2
    word.materials.append(asset_material("Source sign cream", "FFF0D1"))
    return points


def add_studio(scene):
    bpy.ops.mesh.primitive_plane_add(size=100, location=(0, 0, -.002))
    bpy.context.object.name = "Preview-only studio matte"
    bpy.context.object.data.materials.append(asset_material("Studio ground", "A49A88"))

    scene.world = bpy.data.worlds.new("Soft studio sky")
    scene.world.use_nodes = True
    ambient = scene.world.node_tree.nodes["Background"]
    ambient.inputs["Color"].default_value = (.77, .82, .90, 1)
    ambient.inputs["Strength"].default_value = .40

    for name, position, color, power, radius in (
        ("Warm studio key", (-3.7, -4.0, 6.3), (1, .87, .73), 1250, 5.2),
        ("Soft studio fill", (4.0, -1.8, 4.5), (.84, .89, 1), 450, 4.0),
        ("Soft rim", (1.0, 4.0, 4.7), (1, .94, .84), 500, 3.4),
    ):
        light = bpy.data.lights.new(name, "AREA")
        light.shape, light.energy, light.color, light.size = "DISK", power, color, radius
        obj = bpy.data.objects.new(name, light)
        scene.collection.objects.link(obj)
        obj.location = Vector(position)
        obj.rotation_euler = (Vector((0, 0, .65)) - obj.location).to_track_quat("-Z", "Y").to_euler()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("plinth", "post", "art_dir", "output"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    files = {
        "plinth": args.plinth.resolve(),
        "post": args.post.resolve(),
        "counter": (args.art_dir / "htx_bamboo_counter.glb").resolve(),
        "roof": (args.art_dir / "htx_clay_roof.glb").resolve(),
        "fascia": (args.art_dir / "htx_wood_fascia.glb").resolve(),
    }
    if any(not p.is_file() or p.suffix.lower() != ".glb" for p in files.values()):
        parser.error("All five GLB inputs must exist")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rotation = (-VIEW).to_track_quat("-Z", "Y")
    right, up, back = [rotation @ Vector(axis) for axis in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
    points = add_stall(-right * 1.15, {}, "Original")
    points += add_stall(right * 1.15, files, "GLB")
    add_studio(scene)

    xs, ys, zs = ([point.dot(axis) for point in points] for axis in (right, up, back))
    width, height = max(xs)-min(xs), max(ys)-min(ys)
    span = max(height, width / min(w/h for w,h in SIZES)) * 1.19
    data = bpy.data.cameras.new("Farm direction, studio crop")
    data.type = "ORTHO"
    camera = bpy.data.objects.new(data.name, data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera.rotation_euler = rotation.to_euler()
    camera.location = (
        right * ((min(xs) + max(xs)) / 2)
        + up * ((min(ys) + max(ys)) / 2 - .015 * span)
        + back * (max(zs) + 3 * span)
    )

    scene.view_settings.view_transform = "AgX"
    scene.render.engine = "CYCLES"
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 6
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = False
    scene.cycles.seed = 42
    scene.cycles.max_bounces = 4
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.resolution_percentage = 100

    print(f"HTX side-by-side actual assets; original left, GLBs right; shared vertical span {span:.4f}m", flush=True)
    for width, height in SIZES:
        scene.render.resolution_x, scene.render.resolution_y = width, height
        camera.data.ortho_scale = span * width / height
        scene.render.filepath = str(output / f"htx-plinth-comparison-{width}x{height}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
