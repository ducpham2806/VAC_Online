"""Render the imported HoeStrike clip in a fixed preview studio.

blender -b -t 6 --python-exit-code 1 -P render_garden_hoe_strike.py -- MODEL OUTPUT_DIR
"""
import argparse
import hashlib
import subprocess
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_garden_hoe import SIZES, add_studio, camera_for_bounds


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
    clips = [action for action in actions if "HoeStrike" in action.name]
    if not clips:
        raise ValueError("Expected an active HoeStrike animation")
    start = round(min(action.frame_range[0] for action in clips))
    end = round(max(action.frame_range[1] for action in clips))
    if end - start != 30:
        raise ValueError(f"Expected a one-second HoeStrike clip; got frames {start}..{end}")
    meshes = [obj for obj in scene.objects if obj.type == "MESH"]
    points = []
    for frame in range(start, end + 1):
        scene.frame_set(frame)
        frame_points = [obj.matrix_world @ vertex.co for obj in meshes for vertex in obj.data.vertices]
        points.extend(frame_points)
        if frame == start + 18:
            print("Impact minimum vertex Z:", min(p.z for p in frame_points), flush=True)
    print("Motion minimum vertex Z:", min(p.z for p in points), flush=True)
    span = camera_for_bounds(scene, points)
    add_studio(scene, points)
    floor = bpy.data.materials["Warm matte preview-only surface"]
    floor.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.055, 0.035, 0.025, 1)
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
        scene.cycles.samples = 32 if width >= 844 else 12
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)

    for width, height in SIZES:
        render(start + 18, width, height, out / f"strike-{width}x{height}.png")
    for offset, name in [(0, "rest"), (9, "lift"), (30, "return")]:
        render(start + offset, 844, 390, out / f"{name}-844x390.png")
    # Fifteen samples at 15 fps, using cumulative centiseconds for a 1.00 s GIF.
    command = ["convert", "-loop", "0"]
    for i in range(15):
        path = frames / f"hoe-{i:02}.png"
        render(start + 2 * i, 512, 288, path)
        delay = round((i + 1) * 100 / 15) - round(i * 100 / 15)
        command.extend(["-delay", str(delay), str(path)])
    subprocess.run(command + [str(out / "garden_hoe_strike.gif")], check=True)


if __name__ == "__main__":
    main()
