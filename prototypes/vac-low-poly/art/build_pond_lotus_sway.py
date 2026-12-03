"""Animate the static VAC pond lotus. Blender CLI arguments: INPUT.glb OUTPUT.glb [--blend FILE]."""
import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector


LEAF_MATERIALS = {"Leaf", "LeafLight", "LeafEdge", "Vein"}
FLOWER_MATERIALS = {"Petal", "PetalLight", "PetalShade", "Centre", "CentreLight"}


def empty(name, parent=None):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    return obj


def split_lotus(leaf):
    """Separate existing triangles without generating, welding or filling any faces."""
    centre = set()
    bpy.context.view_layer.objects.active = leaf
    leaf.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="DESELECT")
    bpy.ops.object.mode_set(mode="OBJECT")
    for face in leaf.data.polygons:
        material = leaf.material_slots[face.material_index].material.name
        if material not in LEAF_MATERIALS | FLOWER_MATERIALS:
            raise ValueError(f"Unexpected lotus material: {material}")
        face.select = material in FLOWER_MATERIALS
        if material == "Centre":
            centre.update(face.vertices)
    points = [leaf.data.vertices[i].co.copy() for i in centre]
    lowest = min(point.z for point in points)
    # The crown base is a flat ring. Distinct points avoid weighting split normals twice.
    base = {tuple(point) for point in points if abs(point.z - lowest) < 1e-6}
    pivot = sum((Vector(point) for point in sorted(base)), Vector()) / len(base)
    before = set(bpy.context.scene.objects)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.separate(type="SELECTED")
    bpy.ops.object.mode_set(mode="OBJECT")
    flower, = set(bpy.context.scene.objects) - before
    return flower, pivot


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--blend", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    if args.source.resolve() == args.output.resolve():
        parser.error("Choose a separate output to preserve the static GLB.")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(args.source.resolve()))
    leaf = bpy.data.objects["PondLotus"]
    world = leaf.matrix_world.copy()
    flower, local_pivot = split_lotus(leaf)
    root = empty("PondLotusSway")
    pivot = empty("FlowerPivot", root)
    pivot.location = world @ local_pivot
    leaf.name = leaf.data.name = "LotusLeaf"
    leaf.parent = root
    leaf.matrix_basis = world
    flower.name = flower.data.name = "LotusFlower"
    flower.parent = pivot
    flower.matrix_basis = Matrix.Translation(-pivot.location) @ world

    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 1, 73
    scene.render.fps = 30
    # One full sinusoid: same neutral pose and same slope at both ends.
    for frame in range(1, 74):
        phase = math.tau * (frame - 1) / 72
        pivot.rotation_euler.x = math.radians(9) * math.sin(phase) if frame < 73 else 0.
        pivot.keyframe_insert(data_path="rotation_euler", frame=frame)
    animation = pivot.animation_data
    action = animation.action
    action.name = "LotusSway"
    for curve in action.fcurves:
        for key in curve.keyframe_points:
            key.interpolation = "LINEAR"
    animation.action = None
    lane = animation.nla_tracks.new()
    lane.name = "LotusSway"
    lane.strips.new(lane.name, 1, action)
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
        raise RuntimeError("LotusSway export failed")


if __name__ == "__main__":
    main()
