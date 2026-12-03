"""Studio preview. Run blender -b -P SCRIPT -- MODEL.glb OUTPUT_DIR."""
import hashlib
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_pond_lotus import SIZES, add_studio


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    model, output = (Path(arg).resolve() for arg in sys.argv[sys.argv.index("--") + 1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(model))
    root = bpy.data.objects["KitchenWoodenLadle"]
    points = [obj.matrix_world @ vertex.co for obj in [root, *root.children_recursive]
              if obj.type == "MESH" for vertex in obj.data.vertices]
    scene = bpy.context.scene
    # An elevated front-side view reveals the bowl and separates the handle.
    back = Vector((0.93, -0.40, 1.15)).normalized()
    rotation = (-back).to_track_quat("-Z", "Y")
    right, up = [rotation @ Vector(axis) for axis in ((1, 0, 0), (0, 1, 0))]
    xs, ys, zs = ([p.dot(axis) for p in points] for axis in (right, up, back))
    center = right * ((min(xs) + max(xs)) / 2) + up * ((min(ys) + max(ys)) / 2)
    camera_data = bpy.data.cameras.new("Ladle studio")
    camera_data.type = "ORTHO"
    scene.camera = bpy.data.objects.new(camera_data.name, camera_data)
    scene.collection.objects.link(scene.camera)
    scene.camera.location = center + back * (max(zs) + 3)
    scene.camera.rotation_euler = rotation.to_euler()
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
        scene.camera.data.ortho_scale = 1.12 * max(max(xs) - min(xs), (max(ys) - min(ys)) * width / height)
        target = output / f"kitchen-wooden-ladle-{width}x{height}.png"
        scene.render.filepath = str(target)
        bpy.ops.render.render(write_still=True)
        print(target.name, sha(target), flush=True)


if __name__ == "__main__":
    main()
