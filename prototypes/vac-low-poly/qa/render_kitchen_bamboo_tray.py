"""Bamboo tray studio preview at 47 degrees elevation. Run blender -b -P SCRIPT -- MODEL.glb OUTPUT_DIR."""
import hashlib
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_pond_lotus import SIZES, add_studio, camera_for_bounds


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    model, output = (Path(arg).resolve() for arg in sys.argv[sys.argv.index("--") + 1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(model))
    root = bpy.data.objects["KitchenBambooTray"]
    points = [obj.matrix_world @ vertex.co for obj in [root, *root.children_recursive]
              if obj.type == "MESH" for vertex in obj.data.vertices]
    scene = bpy.context.scene
    span = camera_for_bounds(scene, points)
    add_studio(scene, points)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 32
    scene.cycles.max_bounces = 4
    scene.cycles.seed = 42
    scene.cycles.use_denoising = False
    scene.render.resolution_percentage = 100
    scene.render.image_settings.color_mode = "RGB"
    output.mkdir(exist_ok=True, parents=True)
    print("Source GLB SHA-256:", sha(model), flush=True)
    for width, height in SIZES:
        scene.render.resolution_x, scene.render.resolution_y = width, height
        scene.camera.data.ortho_scale = span * width / height
        target = output / f"kitchen-bamboo-tray-{width}x{height}.png"
        scene.render.filepath = str(target)
        bpy.ops.render.render(write_still=True)
        print(target.name, sha(target), flush=True)


if __name__ == "__main__":
    main()
