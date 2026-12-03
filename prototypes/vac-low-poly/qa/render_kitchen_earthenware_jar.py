"""Render the imported KitchenEarthenwareJar GLB in a warm studio for asset QA.

blender -b -t 6 --python-exit-code 1 -P render_kitchen_earthenware_jar.py -- MODEL OUTPUT_DIR
"""
import argparse
import hashlib
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_pond_lotus import SIZES, add_studio


def fit_camera(scene, points):
    back = Vector((3.4, -6.0, 4.5)).normalized()
    rotation = (-back).to_track_quat("-Z", "Y")
    right = rotation @ Vector((1, 0, 0))
    up = rotation @ Vector((0, 1, 0))
    xs, ys, zs = ([point.dot(axis) for point in points] for axis in (right, up, back))
    aspect = min(width / height for width, height in SIZES)
    height = 1.18 * max(max(ys) - min(ys), (max(xs) - min(xs)) / aspect)
    camera = bpy.data.objects.new("Fixed studio view", bpy.data.cameras.new("Earthenware jar elevated three-quarter"))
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
    print("Source GLB SHA-256:", hashlib.sha256(args.model.read_bytes()).hexdigest(), flush=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(args.model.resolve()))
    root = bpy.data.objects.get("KitchenEarthenwareJar")
    if root is None:
        raise ValueError("Expected imported root KitchenEarthenwareJar")
    meshes = [obj for obj in [root, *root.children_recursive] if obj.type == "MESH"]
    points = [obj.matrix_world @ vertex.co for obj in meshes for vertex in obj.data.vertices]
    if not points:
        raise ValueError("No mesh geometry under KitchenEarthenwareJar")
    scene = bpy.context.scene
    span = fit_camera(scene, points)
    add_studio(scene, points)
    floor = bpy.data.materials["Matte blue-gray preview-only surface"]
    floor.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.235, 0.208, 0.182, 1.0)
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
        target = args.output_dir / f"kitchen-earthenware-jar-{width}x{height}.png"
        scene.render.filepath = str(target.resolve())
        bpy.ops.render.render(write_still=True)
        print(target.name, hashlib.sha256(target.read_bytes()).hexdigest(), flush=True)


if __name__ == "__main__":
    main()
