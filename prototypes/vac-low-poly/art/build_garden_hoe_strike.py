"""Blender CLI: -b -P build_garden_hoe_strike.py -- INPUT.glb OUTPUT.glb [--blend FILE]."""
import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--blend", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    if args.source.resolve() == args.output.resolve():
        parser.error("The animation requires a separate output file.")

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(args.source.resolve()))
    hoe = bpy.data.objects["GardenHoe"]
    rest = hoe.matrix_world.copy()
    root = bpy.data.objects.new("GardenHoeStrike", None)
    grip = bpy.data.objects.new("GripPivot", None)
    for obj in (root, grip):
        bpy.context.collection.objects.link(obj)
    grip.parent = root
    # Upper wooden grip, in imported Blender coordinates (Z up).
    pivot = Vector((.2061, .135, .937))
    grip.location = pivot
    hoe.parent = grip
    hoe.matrix_basis = Matrix.Translation(-pivot) @ rest

    # Empty marker at the lowest real vertex on the blade face.
    face_vertices = {v for face in hoe.data.polygons
                     if hoe.material_slots[face.material_index].material.name == "SlateFace"
                     for v in face.vertices}
    tip = bpy.data.objects.new("BladeTip", None)
    bpy.context.collection.objects.link(tip)
    tip.parent = hoe
    tip.location = min((hoe.data.vertices[v].co for v in face_vertices),
                       key=lambda point: (point.z, point.x, point.y))

    scene = bpy.context.scene
    scene.render.fps = 30
    scene.frame_start, scene.frame_end = 1, 31
    # Lift, hold briefly, accelerate into contact, then recover.
    for frame, degrees in [(1, 0), (10, 68), (12, 68), (16, 48),
                           (19, -16), (21, -16), (31, 0)]:
        grip.rotation_euler.y = math.radians(degrees)
        grip.keyframe_insert(data_path="rotation_euler", frame=frame)
    animation = grip.animation_data
    action = animation.action
    action.name = "HoeStrike"
    for curve in action.fcurves:
        for key in curve.keyframe_points:
            key.handle_left_type = "AUTO_CLAMPED"
            key.handle_right_type = "AUTO_CLAMPED"
    animation.action = None
    track = animation.nla_tracks.new()
    track.name = "HoeStrike"
    track.strips.new("HoeStrike", 1, action)
    scene.frame_set(1)
    if args.blend:
        args.blend.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(args.blend.resolve()))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result = bpy.ops.export_scene.gltf(
        filepath=str(args.output.resolve()), export_format="GLB", export_yup=True,
        export_animation_mode="NLA_TRACKS", export_frame_range=True,
        export_anim_slide_to_zero=True, export_cameras=False, export_lights=False)
    if "FINISHED" not in result:
        raise RuntimeError("HoeStrike export failed")


if __name__ == "__main__":
    main()
