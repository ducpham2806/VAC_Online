"""Studio preview. Run blender -b -P SCRIPT -- MODEL.glb OUTPUT_DIR."""
import hashlib
import sys
from pathlib import Path

import bpy
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_pond_lotus import SIZES, add_studio, camera_for_bounds


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    model, output = (Path(arg).resolve() for arg in sys.argv[sys.argv.index("--") + 1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(model))
    root = bpy.data.objects["KitchenClayRoof"]
    # Godot and Blender share +X. Pose only the imported studio instance.
    root.matrix_world = Matrix.Rotation(0.2, 4, "X") @ root.matrix_world
    bpy.context.view_layer.update()
    points = [mesh.matrix_world @ vertex.co for mesh in [root, *root.children_recursive]
              if mesh.type == "MESH" for vertex in mesh.data.vertices]
    print("GLB", digest(model), "studio rotation +0.2 radians around X", flush=True)
    scene = bpy.context.scene
    span = camera_for_bounds(scene, points)
    add_studio(scene, points)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.seed = 42
    scene.cycles.use_denoising = False
    scene.render.resolution_percentage = 100
    scene.render.image_settings.color_mode = "RGB"
    output.mkdir(exist_ok=True, parents=True)
    for width, height in SIZES:
        scene.render.resolution_x, scene.render.resolution_y = width, height
        scene.camera.data.ortho_scale = span * width / height
        target = output / f"kitchen-clay-roof-{width}x{height}.png"
        scene.render.filepath = str(target)
        bpy.ops.render.render(write_still=True)
        print(target.name, digest(target), flush=True)


if __name__ == "__main__":
    main()
