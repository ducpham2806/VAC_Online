"""Render matched asset-only previews of a VAC P2 estate repair pair.

blender --background --threads 6 --python-exit-code 1 --python render_estate_pair.py -- MODELS_DIR OUTPUT_DIR --asset gate
MODELS_DIR contains ASSET_ruined.glb and ASSET_repaired.glb.
This does not render a game scene.
"""

import argparse
from pathlib import Path
import sys

import bpy
from mathutils import Vector


ASSETS = ("gate", "well", "coop", "house")
STATES = ("ruined", "repaired")
SIZES = ((1280, 720), (844, 390))
CPU_THREADS = 6


def point_at(obj, target):
    obj.rotation_euler = (target - obj.location).to_track_quat("-Z", "Y").to_euler()


def import_glb(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    objects = [obj for obj in bpy.data.objects if obj not in before]
    if not objects or not all(obj.type in {"MESH", "EMPTY"} for obj in objects):
        raise ValueError(f"{path.name}: expected a static asset, not a camera/light/scene rig")
    points = [
        obj.matrix_world @ Vector(corner)
        for obj in objects if obj.type == "MESH"
        for corner in obj.bound_box
    ]
    if not points:
        raise ValueError(f"{path.name}: no mesh bounds")
    return objects, points


def shared_camera(scene, points):
    camera_data = bpy.data.cameras.new("Shared orthographic asset camera")
    camera_data.type = "ORTHO"
    camera = bpy.data.objects.new(camera_data.name, camera_data)
    scene.collection.objects.link(camera)
    scene.camera = camera

    # Blender -Y is the artwork's front. Look from above and right.
    offset = Vector((4.5, -7.5, 5.9))
    rotation = (-offset).to_track_quat("-Z", "Y")
    right, up = (rotation @ Vector(axis) for axis in ((1, 0, 0), (0, 1, 0)))
    xs, ys = ([point.dot(axis) for point in points] for axis in (right, up))
    center = right * ((min(xs) + max(xs)) / 2) + up * ((min(ys) + max(ys)) / 2 - 0.09)
    camera.location = center + offset
    camera.rotation_euler = rotation.to_euler()
    # Preserve vertical field of view across the two landscape aspect ratios.
    narrowest = min(width / height for width, height in SIZES)
    return max(max(ys) - min(ys) + 0.54, (max(xs) - min(xs) + 0.70) / narrowest)


def light_and_surface(scene):
    scene.world = bpy.data.worlds.new("Ambient")
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = (0.64, 0.74, 0.85, 1.0)
    background.inputs["Strength"].default_value = 0.36

    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.014))
    plane = bpy.context.object
    material = bpy.data.materials.new("Matte review surface")
    material.use_nodes = True
    shader = material.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (0.30, 0.36, 0.235, 1.0)
    shader.inputs["Roughness"].default_value = 0.95
    plane.data.materials.append(material)

    for name, position, energy, color, diameter in (
        ("Warm daylight key", (-3, -5, 7), 1125, (1.0, 0.84, 0.67), 5.0),
        ("Cool sky fill", (4, -1, 5), 425, (0.73, 0.85, 1.0), 5.0),
        ("Warm gentle rim", (0, 4, 5), 290, (1.0, 0.91, 0.77), 4.0),
    ):
        data = bpy.data.lights.new(name, "AREA")
        data.shape = "DISK"
        data.size, data.energy, data.color = diameter, energy, color
        light = bpy.data.objects.new(name, data)
        scene.collection.objects.link(light)
        light.location = position
        point_at(light, Vector((0, 0, 0.45)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("models_dir", type=Path)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--asset", required=True, choices=ASSETS, help="estate asset file prefix")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    variants = tuple(f"{args.asset}_{state}" for state in STATES)
    inputs = {name: args.models_dir.resolve() / (name + ".glb") for name in variants}
    for path in inputs.values():
        if not path.is_file():
            parser.error(f"missing GLB: {path.name}")
    output = args.output_dir.resolve()
    output.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    imported = {name: import_glb(inputs[name]) for name in variants}
    scene = bpy.context.scene
    world_height = shared_camera(scene, [p for _, points in imported.values() for p in points])
    print(f"VAC {args.asset}: shared orthographic vertical span {world_height:.4f}", flush=True)
    light_and_surface(scene)
    scene.view_settings.view_transform = "AgX"
    scene.render.engine = "CYCLES"
    scene.render.threads_mode = "FIXED"
    scene.render.threads = CPU_THREADS
    scene.cycles.device = "CPU"
    scene.cycles.samples = 20
    scene.cycles.use_denoising = False  # Also works in builds without OpenImageDenoise.
    scene.cycles.seed = 42
    scene.cycles.max_bounces = 4
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.resolution_percentage = 100

    for name in variants:
        for other, (objects, _) in imported.items():
            for obj in objects:
                obj.hide_render = other != name
        for width, height in SIZES:
            scene.render.resolution_x, scene.render.resolution_y = width, height
            scene.camera.data.ortho_scale = world_height * width / height
            scene.render.filepath = str(output / f"{name}-{width}x{height}.png")
            bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
