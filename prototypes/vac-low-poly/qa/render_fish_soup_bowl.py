"""Render the imported FishSoupBowl GLB in a warm studio for asset QA.

blender -b -t 6 --python-exit-code 1 -P render_fish_soup_bowl.py -- MODEL OUTPUT_DIR
"""
import argparse
import hashlib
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
    print("Source GLB SHA-256:", hashlib.sha256(args.model.read_bytes()).hexdigest(), flush=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(args.model.resolve()))
    root = bpy.data.objects.get("FishSoupBowl")
    if root is None:
        raise ValueError("Expected imported root FishSoupBowl")
    meshes = [obj for obj in [root, *root.children_recursive] if obj.type == "MESH"]
    points = [obj.matrix_world @ vertex.co for obj in meshes for vertex in obj.data.vertices]
    if not points:
        raise ValueError("No mesh geometry under FishSoupBowl")
    scene = bpy.context.scene
    span = camera_for_bounds(scene, points) * 0.92
    add_studio(scene, points)
    floor = bpy.data.materials["Matte blue-gray preview-only surface"]
    floor.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.19, 0.16, 0.135, 1.0)
    scene.view_settings.view_transform = "AgX"
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 32
    scene.cycles.max_bounces = 4
    scene.cycles.seed = 42
    scene.cycles.use_denoising = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.resolution_percentage = 100
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for width, height in SIZES:
        scene.render.resolution_x, scene.render.resolution_y = width, height
        scene.camera.data.ortho_scale = span * width / height
        target = args.output_dir / f"fish-soup-bowl-{width}x{height}.png"
        scene.render.filepath = str(target.resolve())
        bpy.ops.render.render(write_still=True)
        print(target.name, hashlib.sha256(target.read_bytes()).hexdigest(), flush=True)


if __name__ == "__main__":
    main()
