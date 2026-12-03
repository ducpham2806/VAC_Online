"""Render a watering-can GLB on a preview-only studio surface, not in-game.

blender --background --threads 6 --python-exit-code 1 --python render_watering_can.py -- MODEL OUTPUT_DIR
"""
import argparse
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SIZES = ((1280, 720), (844, 390))


def import_bounds(model):
    bpy.ops.import_scene.gltf(filepath=str(model))
    objects = list(bpy.context.scene.objects)
    if not all(obj.type in {"MESH", "EMPTY"} for obj in objects):
        raise ValueError("expected only static mesh and transform objects")
    bounds = [
        obj.matrix_world @ Vector(corner)
        for obj in objects if obj.type == "MESH"
        for corner in obj.bound_box
    ]
    if not bounds:
        raise ValueError("GLB has no mesh bounds")
    return bounds


def review_camera(scene, bounds):
    # glTF +Z spout becomes Blender -Y; favor the side so the handle and spout do not stack.
    # Lift above the top rim to show the open fill neck without flattening the profile.
    offset = Vector((6.7, -3.5, 4.3))
    rotation = (-offset).to_track_quat("-Z", "Y")
    right, up, back = [rotation @ Vector(axis) for axis in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
    xs, ys, zs = ([p.dot(axis) for p in bounds] for axis in (right, up, back))
    width, height = max(xs) - min(xs), max(ys) - min(ys)
    narrowest = min(w / h for w, h in SIZES)
    span = max(height, width / narrowest) * 1.32

    camera_data = bpy.data.cameras.new("Watering can orthographic review")
    camera_data.type = "ORTHO"
    camera = bpy.data.objects.new(camera_data.name, camera_data)
    scene.collection.objects.link(camera)
    camera.rotation_euler = rotation.to_euler()
    camera.location = (
        right * ((min(xs) + max(xs)) / 2)
        + up * ((min(ys) + max(ys)) / 2 - span * 0.025)
        + back * (max(zs) + max(2.5, span * 3))
    )
    scene.camera = camera
    return span


def studio(scene, bounds):
    floor_z = min(p.z for p in bounds)
    target = Vector(tuple((min(p[i] for p in bounds) + max(p[i] for p in bounds)) / 2 for i in range(3)))
    scale = max(0.30, max(max(p[i] for p in bounds) - min(p[i] for p in bounds) for i in range(3)))
    scene.world = bpy.data.worlds.new("Soft sky")
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = (0.69, 0.78, 0.91, 1)
    background.inputs["Strength"].default_value = 0.38

    bpy.ops.mesh.primitive_plane_add(size=100, location=(target.x, target.y, floor_z - 0.003))
    floor = bpy.data.materials.new("Matte warm stone preview surface")
    floor.use_nodes = True
    shader = floor.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (0.28, 0.255, 0.215, 1)
    shader.inputs["Roughness"].default_value = 0.93
    bpy.context.object.data.materials.append(floor)

    for name, offset, color, power, size in (
        ("Warm daylight key", (-2.5, -3.8, 5.0), (1.0, 0.84, 0.70), 650, 3.8),
        ("Cool daylight fill", (3.7, -2.2, 2.8), (0.73, 0.85, 1.0), 250, 4.2),
        ("Warm rim", (1.5, 3.6, 4.0), (1.0, 0.94, 0.80), 425, 3.0),
    ):
        light = bpy.data.lights.new(name, "AREA")
        light.shape = "DISK"
        light.size, light.energy, light.color = size * scale, power * scale ** 2, color
        obj = bpy.data.objects.new(name, light)
        scene.collection.objects.link(obj)
        obj.location = target + Vector(offset) * scale
        obj.rotation_euler = (target - obj.location).to_track_quat("-Z", "Y").to_euler()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    model, out = args.model.resolve(), args.output_dir.resolve()
    if model.suffix.lower() != ".glb" or not model.is_file():
        parser.error("MODEL must be an existing .glb file")
    out.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    bounds = import_bounds(model)
    span = review_camera(scene, bounds)
    studio(scene, bounds)
    scene.view_settings.view_transform = "AgX"
    scene.render.engine = "CYCLES"
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 6
    scene.cycles.device = "CPU"
    scene.cycles.samples = 20
    scene.cycles.use_denoising = False
    scene.cycles.seed = 42
    scene.cycles.max_bounces = 4
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.resolution_percentage = 100

    print(f"Watering can asset preview: {model.name}; shared vertical span {span:.4f}m", flush=True)
    for width, height in SIZES:
        scene.render.resolution_x, scene.render.resolution_y = width, height
        scene.camera.data.ortho_scale = span * width / height
        scene.render.filepath = str(out / f"watering_can-{width}x{height}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
