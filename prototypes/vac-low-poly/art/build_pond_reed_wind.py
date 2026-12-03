"""Animate the standalone VAC P2 reed mesh without changing its neutral pose.

blender -b --python-exit-code 1 --python build_pond_reed_wind.py -- OUTPUT.glb

The static source is the sibling build_pond_reed_clump.py. Only local
morph weights animate; no rig, object transform, source GLB write, or mount.
"""

import math
from pathlib import Path
import runpy
import sys

import bpy


NAME = "PondReedWind"
ACTION = "ReedWind"
FIRST, LAST, FPS = 1, 73, 30
LOCK_HEIGHT, TIP_HEIGHT = .080, .542
# Blender coordinates; exporter maps Z up and -Y toward Godot +Z.
WIND_X, WIND_D = .029, -.008


def add_morph_uv(mesh):
    """Add untextured box charts for native glTF tangent generation."""
    layer = mesh.uv_layers.new(name="MorphTangentUV")
    for face in mesh.polygons:
        axis = max(range(3), key=lambda i: abs(face.normal[i]))
        positive = face.normal[axis] >= 0.
        u, v = (axis + 1) % 3, (axis + 2) % 3
        if not positive:
            u, v = v, u
        for i in face.loop_indices:
            pt = mesh.vertices[mesh.loops[i].vertex_index].co
            pu = .02 + .96 * (pt[u] + .60) / 1.20
            pv = .02 + .96 * (pt[v] + .60) / 1.20
            layer.data[i].uv = ((axis + pu) / 3., (int(positive) + pv) / 2.)


def build():
    source = Path(__file__).with_name("build_pond_reed_clump.py")
    make = runpy.run_path(str(source))["make"]
    obj = make()
    obj.name = obj.data.name = NAME
    add_morph_uv(obj.data)
    obj.shape_key_add(name="Basis", from_mix=False)
    morphs = [obj.shape_key_add(name=side, from_mix=False)
              for side in ("BendLeft", "BendRight")]
    for v in obj.data.vertices:
        height = v.co.z
        if height <= LOCK_HEIGHT:
            continue
        u = min(1., (height - LOCK_HEIGHT) / (TIP_HEIGHT - LOCK_HEIGHT))
        # Smooth rise out of the anchored tuft. The neutral rigid overlap
        # of all basal leaves stays exactly as the static sculpt exported.
        gain = u * u * (3. - 2. * u)
        for direction, target in zip((-1., 1.), morphs, strict=True):
            dst = target.data[v.index].co
            dst.x += direction * gain * WIND_X
            dst.y += direction * gain * WIND_D

    scene = bpy.context.scene
    scene.frame_start = FIRST
    scene.frame_end = LAST
    scene.render.fps = FPS
    for frame in range(FIRST, LAST + 1):
        step = frame - FIRST
        phase = 0. if step in (0, 36, 72) else math.sin(math.tau * step / (LAST - FIRST))
        for weight, target in zip((max(0., -phase), max(0., phase)), morphs, strict=True):
            target.value = weight
            target.keyframe_insert(data_path="value", frame=frame, group=ACTION)

    anim = obj.data.shape_keys.animation_data
    action = anim.action
    action.name = ACTION
    for curve in action.fcurves:
        for key in curve.keyframe_points:
            key.interpolation = "LINEAR"
    scene.frame_set(FIRST)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    return obj


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if len(args) != 1 or Path(args[0]).suffix.lower() != ".glb":
        raise SystemExit("Usage after --: OUTPUT.glb")
    output = Path(args[0]).resolve()
    if output == Path(__file__).with_name("pond_reed_clump.glb").resolve():
        raise SystemExit("Use a separate output; the static GLB is not replaced.")
    output.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build()
    result = bpy.ops.export_scene.gltf(
        filepath=str(output), export_format="GLB", use_selection=True,
        export_yup=True, export_cameras=False, export_lights=False,
        export_animations=True, export_animation_mode="ACTIONS",
        export_frame_range=True, export_anim_slide_to_zero=True,
        export_force_sampling=True, export_optimize_animation_size=False,
        export_morph=True, export_morph_normal=True, export_morph_tangent=False,
    )
    if "FINISHED" not in result or not output.is_file():
        raise RuntimeError(f"Pond reed wind GLB export failed: {output}")
    print(f"VAC_POND_REED_WIND_EXPORT {output}", flush=True)


if __name__ == "__main__":
    main()
