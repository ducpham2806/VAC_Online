"""Render the imported LotusSway animation over a matte studio surface.

blender -b -t 6 --python-exit-code 1 -P render_pond_lotus_sway.py -- MODEL OUTPUT_DIR
"""
import argparse
import hashlib
import subprocess
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_pond_lotus import SIZES, add_studio, camera_for_bounds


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
    actions = [obj.animation_data.action for obj in scene.objects
               if obj.animation_data and obj.animation_data.action]
    clips = [a for a in actions if "LotusSway" in a.name]
    if not clips or min(a.frame_range[0] for a in clips) != 0 or max(a.frame_range[1] for a in clips) != 72:
        raise ValueError("Expected active LotusSway animation spanning frames 0..72")
    meshes = [obj for obj in scene.objects if obj.type == "MESH"]
    points = []
    for frame in range(73):
        scene.frame_set(frame)
        points.extend(obj.matrix_world @ vertex.co for obj in meshes for vertex in obj.data.vertices)
    # Tighter crop on true mesh bounds, while preserving a margin through the entire loop.
    span = camera_for_bounds(scene, points) * 0.90
    add_studio(scene, points)
    surface = bpy.data.materials["Matte blue-gray preview-only surface"]
    surface.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.14, 0.29, 0.34, 1)
    scene.view_settings.view_transform = "AgX"
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.use_denoising = False
    scene.cycles.seed = 42
    scene.cycles.max_bounces = 4
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.resolution_percentage = 100

    def render(frame, width, height, path):
        scene.frame_set(frame)
        scene.camera.data.ortho_scale = span * width / height
        scene.render.resolution_x, scene.render.resolution_y = width, height
        scene.cycles.samples = 32 if width >= 844 else 16
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)

    for width, height in SIZES:
        render(18, width, height, out / f"sway-{width}x{height}.png")
    for frame, name in [(0, "start"), (72, "end")]:
        render(frame, 844, 390, out / f"{name}-844x390.png")
    files = []
    for frame in range(0, 72, 3):
        path = frames / f"lotus-{frame:02}.png"
        render(frame, 512, 288, path)
        files.append(str(path))
    subprocess.run(["convert", "-delay", "10", "-loop", "0", *files,
                    str(out / "pond_lotus_sway.gif")], check=True)


if __name__ == "__main__":
    main()
