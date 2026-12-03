"""Render an actual static sweet potato clump in a neutral, ground-level studio.

blender -b -t 6 --python-exit-code 1 --python preview_sweet_potato.py -- MODEL OUTPUT_DIR
"""
import argparse
from pathlib import Path
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view

# Share the existing grounded studio and actual-mesh projection camera.
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from preview_pond_reed_clump import add_studio, camera_for_bounds, import_bounds


# +Z front in glTF is -Y in Blender. Opposing elevated views expose the creeping runners and broad heart leaves.
VIEWS = (
    (1280, 720, (1.60, -5.40, 4.85)),
    (844, 390, (-2.30, -5.40, 4.05)),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--view", choices=("all", "wide", "compact"), default="all")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    model, out = args.model.resolve(), args.output_dir.resolve()
    if model.suffix.lower() != ".glb" or not model.is_file():
        parser.error("MODEL must be an existing .glb")
    out.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    points = import_bounds(model)
    ground = min(point.z for point in points)  # Blender Z is glTF Y.
    if abs(ground) > 1e-5:
        raise ValueError("expected the actual root base at ground level")
    print(f"Actual glTF ground Y={ground:.7f}m", flush=True)
    add_studio(scene, points)
    # Neutral warm earth studio only; contrast with the naturally colored foliage.
    floor = bpy.context.object.active_material
    floor.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.19, 0.164, 0.137, 1.0)
    scene.view_settings.view_transform = "AgX"
    scene.render.engine = "CYCLES"
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 6
    scene.cycles.device = "CPU"
    scene.cycles.samples = 32
    scene.cycles.use_denoising = False
    scene.cycles.seed = 42
    scene.cycles.max_bounces = 4
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.resolution_percentage = 100

    print(f"Sweet potato asset preview: {model.name}", flush=True)
    views = VIEWS if args.view == "all" else VIEWS[:1] if args.view == "wide" else VIEWS[1:]
    for width, height, view in views:
        span = camera_for_bounds(scene, points, view)
        scene.render.resolution_x, scene.render.resolution_y = width, height
        scene.camera.data.ortho_scale = span * width / height
        bpy.context.view_layer.update()
        projected = [world_to_camera_view(scene, scene.camera, p) for p in points]
        margins = (
            min(p.x for p in projected) * width,
            (1 - max(p.x for p in projected)) * width,
            (1 - max(p.y for p in projected)) * height,
            min(p.y for p in projected) * height,
        )
        if min(margins) <= 18 or min(p.z for p in projected) <= 0:
            raise ValueError("actual mesh is not fully framed")
        print(
            f"{width}x{height} camera {view}; actual mesh margins L/R/T/B px "
            + "/".join(f"{margin:.1f}" for margin in margins),
            flush=True,
        )
        scene.render.filepath = str(out / f"sweet-potato-{width}x{height}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
