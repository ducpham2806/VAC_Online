"""Render one actual nón lá GLB on a neutral studio ground; optional underside evidence.

blender -b -t 6 --python-exit-code 1 --python preview_farmer_conical_hat.py -- MODEL.glb OUTPUT_DIR [--underside]
"""
import argparse
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SIZES = ((1280, 720), (844, 390))
UNDERSIDE_SIZE = (640, 480)


def import_bounds(model):
    bpy.ops.import_scene.gltf(filepath=str(model))
    objects = bpy.context.scene.objects
    if any(obj.type not in {"MESH", "EMPTY"} for obj in objects):
        raise ValueError("expected only static mesh and transform objects")
    # Project real vertices so a curved brim does not reserve empty cuboid corners.
    points = [
        obj.matrix_world @ vertex.co
        for obj in objects if obj.type == "MESH"
        for vertex in obj.data.vertices
    ]
    if not points:
        raise ValueError("GLB has no mesh bounds")
    return points


def camera_for_bounds(scene, points, underside=False):
    # +Z glTF maps to Blender -Y. The ordinary view shows straw bands and the cone; the lower view looks up without rotating the GLB.
    offset = Vector((2.25, -4.7, -6.0 if underside else 3.4))
    rotation = (-offset).to_track_quat("-Z", "Y")
    right, up, back = [rotation @ Vector(axis) for axis in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
    xs, ys, zs = ([point.dot(axis) for point in points] for axis in (right, up, back))
    width, height = max(xs) - min(xs), max(ys) - min(ys)
    narrowest = min(w / h for w, h in ((UNDERSIDE_SIZE,) if underside else SIZES))
    span = max(height, width / narrowest) * 1.29
    data = bpy.data.cameras.new("Farmer conical hat orthographic")
    data.type = "ORTHO"
    camera = bpy.data.objects.new(data.name, data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera.rotation_euler = rotation.to_euler()
    camera.location = (
        right * ((min(xs) + max(xs)) / 2)
        + up * ((min(ys) + max(ys)) / 2 - 0.02 * span)
        + back * (max(zs) + max(2.5, span * 3.0))
    )
    return span


def add_studio(scene, points, underside=False):
    lo = Vector(tuple(min(p[i] for p in points) for i in range(3)))
    hi = Vector(tuple(max(p[i] for p in points) for i in range(3)))
    center = (lo + hi) / 2
    scale = max(0.30, *(hi - lo))
    scene.world = bpy.data.worlds.new("Soft studio sky")
    scene.world.use_nodes = True
    ambient = scene.world.node_tree.nodes["Background"]
    ambient.inputs["Color"].default_value = (0.73, 0.80, 0.92, 1.0)
    ambient.inputs["Strength"].default_value = 0.36

    if not underside:
        bpy.ops.mesh.primitive_plane_add(size=100, location=(center.x, center.y, lo.z - 0.002))
        bpy.context.object.name = "Preview ground"
        floor = bpy.data.materials.new("Warm neutral preview-only matte surface")
        floor.use_nodes = True
        shader = floor.node_tree.nodes["Principled BSDF"]
        shader.inputs["Base Color"].default_value = (0.19, 0.18, 0.17, 1.0)
        shader.inputs["Roughness"].default_value = 0.94
        bpy.context.object.data.materials.append(floor)

    for name, offset, color, power, size in (
        ("Warm daylight key", (-3.8, -4.0, 5.2), (1.0, 0.87, 0.73), 650, 4.0),
        ("Soft sky fill", (3.0, -2.1, 3.3), (0.76, 0.85, 1.0), 230, 4.0),
        ("Soft warm backlight", (1.5, 3.0, 4.2), (1.0, 0.93, 0.80), 320, 3.3),
    ):
        light = bpy.data.lights.new(name, "AREA")
        light.shape = "DISK"
        light.size, light.energy, light.color = size * scale, power * scale ** 2, color
        obj = bpy.data.objects.new(name, light)
        scene.collection.objects.link(obj)
        if underside:
            offset = (offset[0], offset[1], -offset[2])
        obj.location = center + Vector(offset) * scale
        obj.rotation_euler = (center - obj.location).to_track_quat("-Z", "Y").to_euler()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--underside", action="store_true", help="add a 640×480 upward view without a studio floor")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    model, out = args.model.resolve(), args.output_dir.resolve()
    if model.suffix.lower() != ".glb" or not model.is_file():
        parser.error("MODEL must be an existing .glb")
    out.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    points = import_bounds(model)
    span = camera_for_bounds(scene, points)
    add_studio(scene, points)
    scene.view_settings.view_transform = "AgX"
    scene.render.engine = "CYCLES"
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 6
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = False
    scene.cycles.seed = 42
    scene.cycles.max_bounces = 4
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.resolution_percentage = 100

    print(f"Farmer conical hat asset preview: {model.name}; shared vertical span {span:.4f}m", flush=True)
    for width, height in SIZES:
        scene.render.resolution_x, scene.render.resolution_y = width, height
        scene.camera.data.ortho_scale = span * width / height
        scene.render.filepath = str(out / f"farmer-conical-hat-{width}x{height}.png")
        bpy.ops.render.render(write_still=True)
    if args.underside:
        # Remove only the studio objects; keep the original asset transform.
        for obj in list(scene.objects):
            if obj.type in {"CAMERA", "LIGHT"} or obj.name == "Preview ground":
                bpy.data.objects.remove(obj, do_unlink=True)
        span = camera_for_bounds(scene, points, underside=True)
        add_studio(scene, points, underside=True)
        width, height = UNDERSIDE_SIZE
        scene.render.resolution_x, scene.render.resolution_y = width, height
        scene.camera.data.ortho_scale = span * width / height
        scene.render.filepath = str(out / f"farmer-conical-hat-underside-{width}x{height}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
