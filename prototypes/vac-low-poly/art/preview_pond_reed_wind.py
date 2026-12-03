"""Render the actual imported ReedWind clip and verify matching loop endpoints.

blender -b -t 6 --python-exit-code 1 --python preview_pond_reed_wind.py -- MODEL OUT_DIR
Add --frames for 36 PNGs (480x270, 15 fps), omitting the duplicate endpoint.
"""
import argparse
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

# Direct use from Blender -b --python, independent of the caller's cwd.
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from preview_pond_reed_clump import add_studio, camera_for_bounds


def sample(scene, meshes, frame):
    whole = math.floor(frame)
    scene.frame_set(whole, subframe=frame - whole)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    points = []
    for original in meshes:
        obj = original.evaluated_get(depsgraph)
        mesh = obj.to_mesh()
        try:
            points.extend(obj.matrix_world @ vertex.co for vertex in mesh.vertices)
        finally:
            obj.to_mesh_clear()
    return points


def distance(a, b):
    return max((u - v).length for u, v in zip(a, b, strict=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--frames", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    model, out = args.model.resolve(), args.output_dir.resolve()
    if model.suffix.lower() != ".glb" or not model.is_file():
        parser.error("MODEL must be an existing .glb")
    out.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = 30
    bpy.ops.import_scene.gltf(filepath=str(model))
    meshes = [obj for obj in scene.objects if obj.type == "MESH"]
    if not meshes or any(obj.type not in {"MESH", "EMPTY"} for obj in scene.objects):
        raise ValueError("expected only animated mesh and transform objects")
    actions = [action for action in bpy.data.actions if action.name == "ReedWind" or action.name.startswith(("ReedWind.", "ReedWind_"))]
    if not actions:
        raise ValueError("expected Blender to import the ReedWind action")
    begin = min(action.frame_range[0] for action in actions)
    end = max(action.frame_range[1] for action in actions)
    if not math.isclose((end - begin) / scene.render.fps, 2.4, abs_tol=0.00001):
        raise ValueError(f"unexpected ReedWind length ({begin}..{end})")

    video_count = 36
    frames = [begin + i * (end - begin) / video_count for i in range(video_count)] + [end]
    poses = [sample(scene, meshes, frame) for frame in frames]
    if not poses[0] or distance(poses[0], poses[-1]) > 1e-6:
        raise ValueError("imported start/end poses do not form a neutral repeat")
    # Select opposing sides from evaluated X displacement, never pose the vertices in the renderer.
    index = max(range(len(poses[0])), key=lambda j: max(abs(p[j].x - poses[0][j].x) for p in poses))
    dx = [p[index].x - poses[0][index].x for p in poses]
    left = min(range(video_count), key=dx.__getitem__)
    right = max(range(video_count), key=dx.__getitem__)
    excursion = distance(poses[left], poses[right])
    if dx[left] >= -1e-4 or dx[right] <= 1e-4:
        raise ValueError("expected imported motion to visibly bend in both directions on X")
    print(
        f"ReedWind imported frames={begin:.4f}..{end:.4f} at 30 fps; "
        f"neutral seam={distance(poses[0], poses[-1]):.8f}m; "
        f"opposed frames={frames[left]:.4f}/{frames[right]:.4f}; "
        f"point shifts={dx[left]:+.5f}/{dx[right]:+.5f}m; posed distance={excursion:.5f}m",
        flush=True,
    )

    points = [point for pose in poses for point in pose]
    add_studio(scene, points)
    span = camera_for_bounds(scene, points, (1.08, -5.4, 2.35))
    scene.view_settings.view_transform = "AgX"
    scene.render.engine = "CYCLES"
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 6
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    scene.cycles.seed = 42
    scene.cycles.max_bounces = 3
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.resolution_percentage = 100

    def render(index, width, height, filepath):
        frame = frames[index]
        whole = math.floor(frame)
        scene.frame_set(whole, subframe=frame - whole)
        scene.render.resolution_x, scene.render.resolution_y = width, height
        scene.camera.data.ortho_scale = span * width / height
        scene.render.filepath = str(filepath)
        bpy.ops.render.render(write_still=True)

    for name, index in (("left", left), ("right", right)):
        for width, height in ((1280, 720), (844, 390)):
            render(index, width, height, out / f"pond-reed-wind-{name}-{width}x{height}.png")
    if args.frames:
        sequence = out / "sequence"
        sequence.mkdir(exist_ok=True)
        # Budget motion frames separately. Deterministic seed, no audio or synthetic poses.
        scene.cycles.samples = 6
        for index in range(video_count):
            render(index, 480, 270, sequence / f"wind-{index:02}.png")


if __name__ == "__main__":
    main()
