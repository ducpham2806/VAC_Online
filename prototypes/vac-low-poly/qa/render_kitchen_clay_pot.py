"""Preview PotLidLift from its exported GLB in a fixed studio.

blender -b -t 6 --python-exit-code 1 -P render_kitchen_clay_pot.py -- MODEL OUTPUT_DIR
"""
import argparse
import hashlib
import subprocess
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_pond_lotus import SIZES, add_studio


def fit_camera(scene, points):
    back = Vector((1.2, 6.0, 1.8)).normalized()
    rotation = (-back).to_track_quat("-Z", "Y")
    right = rotation @ Vector((1, 0, 0))
    up = rotation @ Vector((0, 1, 0))
    xs, ys, zs = ([point.dot(axis) for point in points] for axis in (right, up, back))
    aspect = min(width / height for width, height in SIZES)
    height = 1.18 * max(max(ys) - min(ys), (max(xs) - min(xs)) / aspect)
    camera = bpy.data.objects.new("Fixed studio view", bpy.data.cameras.new("Pot review"))
    scene.collection.objects.link(camera)
    camera.data.type = "ORTHO"
    camera.rotation_euler = rotation.to_euler()
    camera.location = (right * ((min(xs) + max(xs)) / 2) + up * ((min(ys) + max(ys)) / 2)
                       + back * (max(zs) + max(3, height * 3)))
    scene.camera = camera
    return height


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    out = args.output_dir.resolve()
    frames = out / "frames"
    frames.mkdir(parents=True, exist_ok=True)
    print("Source GLB SHA-256:", hashlib.sha256(args.model.read_bytes()).hexdigest(), flush=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = 30
    bpy.ops.import_scene.gltf(filepath=str(args.model.resolve()))
    root = bpy.data.objects.get("KitchenClayPot")
    if root is None:
        raise ValueError("KitchenClayPot root missing")
    objects = [root, *root.children_recursive]
    clips = [obj.animation_data.action for obj in objects if obj.animation_data and obj.animation_data.action
             and "PotLidLift" in obj.animation_data.action.name]
    if not clips or min(a.frame_range[0] for a in clips) != 0 or max(a.frame_range[1] for a in clips) != 60:
        raise ValueError("Expected PotLidLift on frames 0..60 at 30 fps")
    points = []
    meshes = [obj for obj in objects if obj.type == "MESH"]
    for frame in range(61):
        scene.frame_set(frame)
        points.extend(obj.matrix_world @ vertex.co for obj in meshes for vertex in obj.data.vertices)
    height = fit_camera(scene, points)
    add_studio(scene, points)
    floor = bpy.data.materials["Matte blue-gray preview-only surface"]
    floor.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.17, 0.165, 0.15, 1)
    scene.view_settings.view_transform = "AgX"
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.use_denoising = False
    scene.cycles.seed = 42
    scene.cycles.max_bounces = 4
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.resolution_percentage = 100

    def render(frame, width, height_px, path):
        scene.frame_set(frame)
        scene.camera.data.ortho_scale = height * width / height_px
        scene.render.resolution_x, scene.render.resolution_y = width, height_px
        scene.cycles.samples = 32 if width >= 844 else 16
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)

    for width, height_px in SIZES:
        render(30, width, height_px, out / f"open-{width}x{height_px}.png")
    for frame, name in [(0, "closed"), (60, "return")]:
        render(frame, 844, 390, out / f"{name}-844x390.png")
    files = []
    for frame in range(0, 60, 3):
        path = frames / f"lid-{frame:02}.png"
        render(frame, 512, 288, path)
        files.append(str(path))
    subprocess.run(["convert", "-delay", "10", "-loop", "0", *files,
                    str(out / "kitchen_clay_pot.gif")], check=True)


if __name__ == "__main__":
    main()
