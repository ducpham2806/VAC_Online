"""Build a liftable, hollow variant of the existing VAC kitchen pot.

blender -b -P build_kitchen_clay_pot.py -- OUTPUT.glb [--source FILE] [--blend FILE]
"""
import argparse
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix


def empty(name, parent=None):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    return obj


def remove_discs(obj, heights):
    """Keep the source silhouette and remove only horizontal closure triangles."""
    edit = bmesh.new()
    edit.from_mesh(obj.data)
    for height in heights:
        faces = [f for f in edit.faces if all(abs(v.co.z - height) < 1e-5 for v in f.verts)]
        if not faces:
            raise ValueError(f"Missing cap at {height} in {obj.name}")
        bmesh.ops.delete(edit, geom=faces, context="FACES")
    edit.to_mesh(obj.data)
    edit.free()
    obj.data.update()


def add_interior(body, rim):
    # Follow the 12-sided source rim exactly, then descend along the inside
    # of the shoulder. The only horizontal cap is the floor of the cavity.
    rings = [(.530, .712), (.477, .712), (.467, .691), (.469, .661),
             (.551, .573), (.615, .467), (.622, .355), (.531, .217),
             (.409, .105), (.330, .071)]
    sides = 12
    vertices = [(r * math.cos(math.tau * i / sides),
                 r * math.sin(math.tau * i / sides), z)
                for r, z in rings for i in range(sides)]
    faces = []
    for j in range(len(rings) - 1):
        for i in range(sides):
            a, b = j * sides + i, j * sides + (i + 1) % sides
            faces.append((a, b, b + sides, a + sides))
    start = (len(rings) - 1) * sides
    faces.append(tuple(range(start, start + sides)))
    mesh = bpy.data.meshes.new("PotInterior")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    mesh.materials.append(rim.data.materials[0])
    mesh.materials.append(body.data.materials[0])
    for face in mesh.polygons:
        face.material_index = int(face.index >= sides * 2)
    obj = bpy.data.objects.new("PotInterior", mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = body


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--source", type=Path, help="Source noi-dat.glb; defaults to the repository asset.")
    parser.add_argument("--blend", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    prototypes = Path(__file__).resolve().parents[2]
    default_source = prototypes / "vac-p2-godot/Godot-Thu-Trung-Hai-O/asset/noi-dat.glb"
    source = (args.source or default_source).resolve()
    if args.output.resolve() == source:
        parser.error("Use a separate path for the animated variant.")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    root = empty("KitchenClayPot")
    body = bpy.data.objects["ThanNoi"]
    rim = bpy.data.objects["VienNoi"]
    remove_discs(body, [.700])
    remove_discs(rim, [.656, .712])
    body.name = "PotBody"
    rim.name = "PotRim"
    body.parent = root
    rim.parent = body
    add_interior(body, rim)

    pivot = empty("LidPivot", root)
    seat = .710
    pivot.location.z = seat
    for original, name in [("NapNoi", "PotLid"), ("NumNap", "LidKnob")]:
        obj = bpy.data.objects[original]
        rest = obj.matrix_world.copy()
        obj.name = name
        obj.parent = pivot
        obj.matrix_basis = Matrix.Translation((0, 0, -seat)) @ rest
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 1, 61
    scene.render.fps = 30
    for frame in range(1, 62):
        lift = (1 - math.cos(math.tau * (frame - 1) / 60)) * .5
        pivot.location.z = seat + .120 * lift
        pivot.rotation_euler.x = math.radians(4) * lift
        pivot.keyframe_insert(data_path="location", frame=frame)
        pivot.keyframe_insert(data_path="rotation_euler", frame=frame)
    animation = pivot.animation_data
    action = animation.action
    action.name = "PotLidLift"
    for curve in action.fcurves:
        for key in curve.keyframe_points:
            key.interpolation = "LINEAR"
    animation.action = None
    lane = animation.nla_tracks.new()
    lane.name = "PotLidLift"
    lane.strips.new(action.name, 1, action)
    scene.frame_set(1)
    if args.blend:
        args.blend.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(args.blend.resolve()))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result = bpy.ops.export_scene.gltf(filepath=str(args.output.resolve()), export_format="GLB",
                                      export_animation_mode="NLA_TRACKS", export_frame_range=True,
                                      export_anim_slide_to_zero=True, export_cameras=False,
                                      export_lights=False)
    if "FINISHED" not in result:
        raise RuntimeError("PotLidLift export failed")


if __name__ == "__main__":
    main()
