#!/usr/bin/env python3
"""Independently verify a standalone reed wind asset against its static geometry."""

import argparse
from collections import Counter
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile

from check_farmer_work_shirt import has_external_uri, require, run

MODEL_NAME = "PondReedWind"
CLIP = "ReedWind"
TIP = (-.046, .542, -.092)
TARGETS = ("BendLeft", "BendRight")
TIMES = (0., .6, 1.2, 1.8, 2.4)
EPS = 1e-6
FORMATS = {5121: "B", 5123: "H", 5125: "I", 5126: "f"}


def glb(path):
    blob = path.read_bytes()
    require(28 <= len(blob) <= 250_000, "file size outside standalone GLB range")
    require(struct.unpack_from("<4sII", blob) == (b"glTF", 2, len(blob)), "not a complete GLB v2")
    json_count, json_kind = struct.unpack_from("<I4s", blob, 12)
    require(json_kind == b"JSON" and json_count % 4 == 0 and 28 + json_count <= len(blob), "bad GLB JSON chunk")
    binary_count, binary_kind = struct.unpack_from("<I4s", blob, 20 + json_count)
    require(binary_kind == b"BIN\0" and binary_count % 4 == 0
            and 28 + json_count + binary_count == len(blob), "bad GLB binary chunk")
    doc = json.loads(blob[20:20 + json_count])
    require(doc.get("asset", {}).get("version") == "2.0" and not has_external_uri(doc), "invalid/external glTF asset")
    return blob, doc, blob[28 + json_count:]


def reading(doc, bin_data, buffer_idx, byte_offset, fmt, count, padded=False):
    view = doc["bufferViews"][buffer_idx]
    size = struct.calcsize("<" + fmt)
    offset, extent = view.get("byteOffset", 0), view["byteLength"]
    step = view.get("byteStride", size) if padded else size
    require(view["buffer"] == 0 and count >= 0 and byte_offset >= 0 and offset >= 0 and step >= size
            and offset + extent <= len(bin_data)
            and (count == 0 or byte_offset + (count - 1) * step + size <= extent),
            "accessor outside embedded buffer")
    return [struct.unpack_from("<" + fmt, bin_data, offset + byte_offset + i * step)
            for i in range(count)]


def array(doc, bin_data, index, kind, valid_types):
    item = doc["accessors"][index]
    comp, count = item["componentType"], item["count"]
    require(item["type"] == kind and comp in valid_types and type(count) is int and 0 < count <= 12_000,
            f"unexpected {kind} reader shape or component type")
    width = {"VEC3": 3, "VEC2": 2, "SCALAR": 1}[kind]
    fmt = FORMATS[comp] * width
    if "bufferView" in item:
        values = reading(doc, bin_data, item["bufferView"], item.get("byteOffset", 0), fmt, count, padded=True)
    else:
        require("sparse" in item, "missing accessor source")
        values = [tuple(0 for _ in range(width))] * count
    if "sparse" in item:
        sparse = item["sparse"]
        indices, replacement = sparse["indices"], sparse["values"]
        sparse_count = sparse["count"]
        require(0 < sparse_count <= count and indices["componentType"] in (5121, 5123, 5125),
                "invalid sparse morph shape")
        at = reading(doc, bin_data, indices["bufferView"], indices.get("byteOffset", 0),
                     FORMATS[indices["componentType"]], sparse_count)
        vv = reading(doc, bin_data, replacement["bufferView"], replacement.get("byteOffset", 0), fmt, sparse_count)
        spots = [k[0] for k in at]
        require(all(0 <= p < count for p in spots) and spots == sorted(set(spots)), "invalid sparse indexes")
        for i, v in zip(spots, vv):
            values[i] = v
    require(all(math.isfinite(n) for value in values for n in value), "nonfinite GLB vector")
    return values


def mesh_lines(doc, data, target_names=()):
    mesh = doc["meshes"][0]
    triangles, anchored, moving = Counter(), 0, 0
    tip_morphs = set()
    for primitive in mesh["primitives"]:
        require(primitive.get("mode", 4) == 4, "expected triangle source geometry")
        original = array(doc, data, primitive["attributes"]["POSITION"], "VEC3", {5126})
        indices = array(doc, data, primitive["indices"], "SCALAR", {5121, 5123, 5125})
        require(len(indices) % 3 == 0 and all(0 <= i[0] < len(original) for i in indices), "invalid triangle indexes")
        vertex = [tuple(round(n, 6) for n in original[i[0]]) for i in indices]
        material = doc["materials"][primitive["material"]]["name"]
        # Preserve winding but elect a canonical first vertex.
        for a, b, c in zip(vertex[::3], vertex[1::3], vertex[2::3]):
            triangles[(material, min((a, b, c), (b, c, a), (c, a, b)))] += 1
        if not target_names:
            continue
        attributes = primitive["attributes"]
        require(set(attributes) == {"POSITION", "NORMAL", "TEXCOORD_0"},
                "expected one nontextured UV0 set for native tangent import, no extra vertex attributes")
        uv = array(doc, data, attributes["TEXCOORD_0"], "VEC2", {5126})
        require(len(uv) == len(original), "UV0 count differs from source positions")
        coords = [uv[i[0]] for i in indices]
        require(all(abs((b[0]-a[0]) * (c[1]-a[1]) - (b[1]-a[1]) * (c[0]-a[0])) > 1e-10
                    for a, b, c in zip(coords[::3], coords[1::3], coords[2::3])),
                "UV0 has a degenerate triangle; Godot cannot generate tangents reliably")
        targets = primitive.get("targets", [])
        require(len(targets) == len(target_names) and all(set(target) in ({"POSITION"}, {"POSITION", "NORMAL"})
                                                         for target in targets),
                "each primitive must declare the two position morphs without extra channels")
        deltas = [array(doc, data, target["POSITION"], "VEC3", {5126}) for target in targets]
        require(all(len(vectors) == len(original) for vectors in deltas), "bad morph vector count")
        for pos, left, right in zip(original, *deltas):
            require(max(abs(l + r) for l, r in zip(left, right)) <= 3e-6,
                    "morph positions are not truly opposing vectors")
            require(max(abs(left[1]), abs(right[1])) <= EPS, "reed wind changes vertical height")
            if pos[1] <= .08 + EPS:
                require(max(map(abs, (*left, *right))) <= EPS, "stationary root moved in a morph target")
                anchored += 1
            elif max(map(abs, left)) > 1e-4:
                moving += 1
            if math.dist(pos, TIP) <= 1e-5:
                tip_morphs.add(tuple(tuple(round(v, 7) for v in point) for point in (left, right)))
    if target_names:
        require(anchored > 0 and moving > 0 and len(tip_morphs) == 1,
                "missing stationary root, moving tips, or exact tall tip")
    return triangles, anchored, moving, next(iter(tip_morphs), ())


def pose(samples, t):
    for (a, av), (b, bv) in zip(samples, samples[1:]):
        if a - EPS <= t <= b + EPS:
            f = (t - a) / (b - a)
            return [(1. - f) * u + f * v for u, v in zip(av, bv)]
    raise ValueError(f"time {t} outside animation")


def inspect(wind_path, static_path):
    blob, wind, binary = glb(wind_path)
    static_raw, static, static_bin = glb(static_path)
    require(len(wind["nodes"]) == len(wind["meshes"]) == len(wind["scenes"]) == 1,
            "expected one self-contained animated root, mesh and scene")
    mesh, node = wind["meshes"][0], wind["nodes"][0]
    require(mesh.get("name") == node.get("name") == MODEL_NAME and node.get("mesh") == 0
            and wind["scenes"][0]["nodes"] == [0] and wind.get("scene", 0) == 0, "unexpected animated mesh/node name")
    allowed_node = {"mesh", "name", "weights", "translation", "rotation", "scale"}
    require(set(node) <= allowed_node and node.get("translation", [0, 0, 0]) == [0, 0, 0]
            and node.get("rotation", [0, 0, 0, 1]) == [0, 0, 0, 1]
            and node.get("scale", [1, 1, 1]) == [1, 1, 1],
            "identity node, no transforms, children, skin or camera expected")
    require(not any(wind.get(k) for k in ("textures", "images", "skins", "cameras"))
            and not wind.get("extensions"), "no texture, rig, camera or effects expected")
    require(wind.get("materials") == static.get("materials"), "wind changes static approved swatches")
    names = tuple(mesh.get("extras", {}).get("targetNames", ()))
    require(names == TARGETS and mesh.get("weights", [0, 0]) == [0, 0]
            and node.get("weights", [0, 0]) == [0, 0], "unapproved blend shapes or nonneutral base weights")

    original, *_ = mesh_lines(static, static_bin)
    animated, anchored, moving, tip = mesh_lines(wind, binary, names)
    require(animated == original and sum(animated.values()) == 480, "neutral geometry differs from approved static clump")

    animations = wind.get("animations", [])
    require(len(animations) == 1 and animations[0].get("name") == CLIP, "expected one ReedWind clip")
    animation = animations[0]
    require(len(animation["channels"]) == len(animation["samplers"]) == 1, "unexpected animation tracks")
    channel, sampler = animation["channels"][0], animation["samplers"][0]
    require(channel == {"sampler": 0, "target": {"node": 0, "path": "weights"}},
            "only actual morph weights may animate; no root transforms")
    require(sampler.get("interpolation", "LINEAR") == "LINEAR", "unexpected reed interpolation")
    times = [v[0] for v in array(wind, binary, sampler["input"], "SCALAR", {5126})]
    weights = [v[0] for v in array(wind, binary, sampler["output"], "SCALAR", {5126})]
    require(len(times) >= 5 and len(weights) == 2 * len(times) and abs(times[0]) <= EPS
            and abs(times[-1] - 2.4) <= EPS and all(a < b for a, b in zip(times, times[1:])),
            "ReedWind must contain 0–2.4s paired increasing samples")
    require(all(-EPS <= w <= 1 + EPS for w in weights), "morph weights outside 0–1")
    samples = list(zip(times, zip(weights[::2], weights[1::2])))
    frames = []
    for i, t in enumerate(TIMES):
        w = pose(samples, t)
        delta = [sum(w[channel] * tip[channel][axis] for channel in range(2)) for axis in range(3)]
        if i in (0, 2, 4):
            require(max(map(abs, (*w, *delta))) <= 1e-5, f"nonneutral phase at {t}s")
        else:
            direction = 1 if i == 1 else -1
            require(.022 <= direction * delta[0] <= .038 and .003 <= direction * delta[2] <= .013,
                    f"expected opposing actual tip motion at {t}s: {delta}")
        frames.append({"time": t, "weights": w, "tip_delta": delta})
    require(max(abs(a + b) for a, b in zip(frames[1]["tip_delta"], frames[3]["tip_delta"])) <= 1e-4,
            "opposite extreme tip shifts did not cancel")
    return blob, {"sha256": hashlib.sha256(blob).hexdigest(), "static_sha256": hashlib.sha256(static_raw).hexdigest(),
                  "bytes": len(blob), "triangles": sum(animated.values()), "material_count": len(wind["materials"]),
                  "motion_samples": len(times), "anchored_vertex_slots": anchored, "moving_vertex_slots": moving,
                  "morph_names": names, "tip": TIP, "target_tip_deltas": tip, "frames": frames}


def native(blob, report, args):
    exe = shutil.which(os.path.expanduser(args.godot))
    require(exe is not None, "Godot 4.7.2 is unavailable; use --godot")
    with tempfile.TemporaryDirectory(prefix="vac-reed-wind-import-") as tmp:
        root = Path(tmp)
        project = root / "project"
        project.mkdir()
        (project / "project.godot").write_text(
            'config_version=5\n[application]\nconfig/name="VAC isolated reed wind"\n'
            '[rendering]\nrenderer/rendering_method="gl_compatibility"\n', encoding="utf-8")
        (project / "pond_reed_wind.glb").write_bytes(blob)
        (project / "expect.json").write_text(json.dumps(report), encoding="utf-8")
        source = Path(__file__).resolve().parent.parent / "qa" / "check_pond_reed_wind.gd"
        shutil.copyfile(source, project / "check.gd")
        env = dict(os.environ)
        for key in ("XDG_CACHE_HOME", "XDG_CONFIG_HOME", "XDG_DATA_HOME"):
            env[key] = str(root / key)
        command = [str(Path(exe).resolve()), "--headless", "--path", str(project)]
        run([*command, "--editor", "--import"], env, args.logs_dir / "import.log" if args.logs_dir else None)
        run([*command, "--script", "res://check.gd"], env,
            args.logs_dir / "seek.log" if args.logs_dir else None, "POND_REED_WIND_IMPORT_SMOKE PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wind", type=Path)
    parser.add_argument("--static", type=Path, required=True)
    parser.add_argument("--godot", default=os.getenv("GODOT_BIN", "godot"))
    parser.add_argument("--logs-dir", type=Path)
    args = parser.parse_args()
    try:
        blob, report = inspect(args.wind, args.static)
        print("POND_REED_WIND_RAW", json.dumps(report, sort_keys=True))
        if args.logs_dir:
            args.logs_dir.mkdir(parents=True, exist_ok=True)
            (args.logs_dir / "container.json").write_text(json.dumps(report, sort_keys=True) + "\n", encoding="utf-8")
        native(blob, report, args)
        return 0
    except (OSError, ValueError, TypeError, AttributeError, KeyError, IndexError, struct.error, subprocess.SubprocessError) as exc:
        print(f"QA_FAIL {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
