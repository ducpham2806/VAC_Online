"""Blender: -b -P build_rice_bowl_icon.py -- OUTPUT_DIR [--source bat-com.glb] [--blend FILE]."""
import argparse
import hashlib
import math
import sys
import tempfile
from pathlib import Path

import bpy
from mathutils import Vector
from PIL import Image


SOURCE_SHA = "fd7643388a25580fc65807e1a6d7b94ad6b6419357ac5b327d59ae8998f956cf"


def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def area(scene, name, xyz, energy, size):
    light = bpy.data.lights.new(name, "AREA")
    light.energy = energy
    light.shape = "DISK"
    light.size = size
    obj = bpy.data.objects.new(name, light)
    scene.collection.objects.link(obj)
    obj.location = xyz
    aim(obj, (0, 0, .20))


def grain_marks(scene):
    # The GLB represents rice as a single mound. Seat a handful of icon-scale
    # grains on that surface, using the imported material and leaving the GLB intact.
    mound = bpy.data.objects["Com"]
    grains = bpy.data.collections.new("Icon rice details")
    scene.collection.children.link(grains)
    marks = [(-.18, -.09, 20), (-.07, -.18, -24), (.10, -.13, 47),
             (-.11, .05, 63), (.025, .015, -10), (.17, .065, 30),
             (-.05, .17, 12), (.16, -.04, -43)]
    for i, (x, y, angle) in enumerate(marks):
        hit, point, normal, _ = mound.ray_cast(Vector((x, y, 1)), Vector((0, 0, -1)))
        if not hit:
            raise RuntimeError("Rice mark missed the mound")
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
        mark = bpy.context.object
        mark.name = f"RiceDetail{i + 1:02d}"
        mark.users_collection[0].objects.unlink(mark)
        grains.objects.link(mark)
        mark.location = point + .003 * normal
        mark.scale = (.033, .014, .013)
        mark.rotation_euler = normal.to_track_quat("Z", "Y").to_euler()
        mark.rotation_euler.rotate_axis("Z", math.radians(angle))
        mark.data.materials.append(mound.data.materials[0])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--blend", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    default = Path(__file__).resolve().parents[2] / "vac-p2-godot/Godot-Thu-Trung-Hai-O/asset/bat-com.glb"
    source = (args.source or default).resolve()
    if hashlib.sha256(source.read_bytes()).hexdigest() != SOURCE_SHA:
        parser.error("Expected the verified VAC bat-com.glb")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    scene = bpy.context.scene
    grain_marks(scene)
    camera = bpy.data.cameras.new("Inventory portrait")
    camera.type = "ORTHO"
    camera.ortho_scale = .97
    obj = bpy.data.objects.new(camera.name, camera)
    scene.collection.objects.link(obj)
    obj.location = (1.18, -1.79, 1.39)
    aim(obj, (0, 0, .224))
    scene.camera = obj
    scene.world = bpy.data.worlds.new("Soft studio")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (.8, .8, .8, 1)
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = .24
    area(scene, "Key", (-1.45, -.95, 2.7), 90, 1.35)
    area(scene, "Front fill", (1.7, -1.2, 1.0), 36, 2.0)
    area(scene, "Edge", (.6, 1.4, 1.8), 50, 1.1)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 36
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.use_denoising = False
    scene.cycles.seed = 23
    scene.render.film_transparent = True
    scene.view_settings.view_transform = "AgX"
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"
    scene.render.resolution_x = scene.render.resolution_y = 384
    scene.render.resolution_percentage = 100
    if args.blend:
        args.blend.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(args.blend.resolve()))
    args.output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        scene.render.filepath = str(Path(tmp) / "portrait.png")
        bpy.ops.render.render(write_still=True)
        with Image.open(scene.render.filepath) as image:
            for size in (32, 48, 96):
                # Resample premultiplied channels to avoid a matte on transparent edges.
                icon = image.convert("RGBa").resize((size, size), Image.Resampling.LANCZOS)
                output = args.output / f"rice-bowl-{size}.png"
                rgba = icon.convert("RGBA")
                # Lanczos can leave faint ringing at the canvas perimeter.
                # A stronger edge indicates bad framing and must fail the build.
                rim = {(x, y) for i in range(size)
                       for x, y in ((i, 0), (i, size - 1), (0, i), (size - 1, i))}
                edge = [rgba.getpixel(pos)[3] for pos in rim]
                print(f"{size}px perimeter before cleanup: max alpha {max(edge)}/255, "
                      f"{sum(bool(v) for v in edge)} nonzero pixels")
                if max(edge) > 4:
                    raise ValueError(f"{size}px silhouette too close to image boundary")
                for pos in rim:
                    rgba.putpixel(pos, (0, 0, 0, 0))
                rgba.save(output)
                print(output.name, hashlib.sha256(output.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
