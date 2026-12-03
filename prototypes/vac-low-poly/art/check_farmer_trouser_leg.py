#!/usr/bin/env python3
"""Check a standalone VAC trouser-leg mesh, then cold-import in a disposable Godot project."""

import argparse
from collections import Counter, defaultdict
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

from check_farmer_work_shirt import (
    NATIVE_CHECK, PROJECT, _cross, _dot, _reached, _sub, _vectors,
    has_external_uri, require, run, surface_hits,
)


NAME = "FarmerTrouserLeg"
MAX_TRIANGLES = 550
SHAPE = "0.17, 0.42, 0.19"
MODEL = "farmer_trouser_leg.glb"


def mesh_solid(faces):
    """Validate a single positive, outward orientable welded shell."""
    edges, directed = Counter(), Counter()
    neighbors = defaultdict(set)
    links = defaultdict(lambda: defaultdict(set))
    seen = set()
    volume = 0.
    for a, b, c in faces:
        key = tuple(sorted((a, b, c)))
        normal = _cross(_sub(b, a), _sub(c, a))
        require(key not in seen and _dot(normal, normal) > 1e-14, "duplicate or degenerate triangle")
        seen.add(key)
        volume += _dot(a, _cross(b, c)) / 6.
        for u, v, w in ((a, b, c), (b, c, a), (c, a, b)):
            edges[tuple(sorted((u, v)))] += 1
            directed[(u, v)] += 1
            neighbors[u].add(v)
            neighbors[v].add(u)
            links[u][v].add(w)
            links[u][w].add(v)
    require(all(n == 2 for n in edges.values()), "not watertight: a welded edge does not have two faces")
    require(all(directed[(a, b)] == directed[(b, a)] == 1 for a, b in edges), "inconsistent face orientation")
    require(len(_reached(next(iter(neighbors)), neighbors)) == len(neighbors), "unexpected detached leg geometry")
    require(all(all(len(n) == 2 for n in link.values()) and len(_reached(next(iter(link)), link)) == len(link)
                for link in links.values()), "pinched nonmanifold vertex")
    require(len(neighbors) - len(edges) + len(faces) == 2 and volume > 1e-8,
            "expected one outward closed genus-zero shell with positive volume")
    return neighbors, {"vertices": len(neighbors), "edges": len(edges), "triangles": len(faces),
                       "signed_volume": round(volume, 8)}


def y_slice_width(faces, y):
    xs = []
    for a, b, c in faces:
        for u, v in ((a, b), (b, c), (c, a)):
            if min(u[1], v[1]) < y < max(u[1], v[1]):
                xs.append(u[0] + (y-u[1]) * (v[0]-u[0]) / (v[1]-u[1]))
    require(xs and max(xs) > min(xs), f"no bounded contour at Y={y}")
    return max(xs) - min(xs)


def features(faces, names):
    """Witness a visible center ridge from the front and a narrower lower cuff."""
    crease = []
    for y in (.14, .20, .26, .32):
        center, visible = surface_hits(faces, names, 0., y, depth_axis=2)
        sides = [surface_hits(faces, names, x, y, depth_axis=2)[0] for x in (-.023, .023)]
        if center is not None and "TrouserCrease" in visible and all(
                side is not None and center - side > .001 for side in sides):
            crease.append({"y": y, "front_z": center, "side_z": sides})
    require(len(crease) >= 3, f"+Z must show the true center crease rising above both sides: {crease}")
    cuff, thigh = y_slice_width(faces, .045), y_slice_width(faces, .355)
    require(cuff < thigh - .01, f"expected visibly narrower cuff: {cuff} vs {thigh}")
    return {"front_crease": crease, "cuff_width": round(cuff, 6), "thigh_width": round(thigh, 6)}


def inspect(path):
    blob = path.read_bytes()
    require(28 <= len(blob) <= 65_000, "GLB payload is outside 28–65000 bytes")
    require(struct.unpack_from("<4sII", blob) == (b"glTF", 2, len(blob)), "not a complete GLB v2")
    json_size, kind = struct.unpack_from("<I4s", blob, 12)
    require(kind == b"JSON" and json_size % 4 == 0 and json_size <= len(blob) - 28,
            "missing/corrupt embedded JSON chunk")
    bin_size, kind = struct.unpack_from("<I4s", blob, 20 + json_size)
    require(kind == b"BIN\0" and bin_size % 4 == 0 and 28 + json_size + bin_size == len(blob),
            "missing/corrupt embedded BIN chunk")
    doc = json.loads(blob[20:20 + json_size])
    binary = blob[28 + json_size:]
    require(doc.get("asset", {}).get("version") == "2.0", "unexpected glTF version")
    require(not has_external_uri(doc), "GLB has a nonembedded URI")
    require(not any(doc.get(key) for key in ("images", "textures", "skins", "animations", "cameras")),
            "standalone leg must have no images, textures, rig, animation or camera")
    allowed = {"KHR_materials_specular"}
    require(set(doc.get("extensionsUsed", ())) <= allowed and set(doc.get("extensionsRequired", ())) <= allowed
            and not doc.get("extensions"), "unexpected GLB extension")
    require(doc.get("scene", 0) == 0 and len(doc["scenes"]) == 1 and doc["scenes"][0]["nodes"] == [0],
            "expected one standalone scene")
    require(len(doc["nodes"]) == len(doc["meshes"]) == 1, "expected one node and one mesh")
    root, mesh = doc["nodes"][0], doc["meshes"][0]
    require(root.get("name") == mesh.get("name") == NAME and root.get("mesh") == 0,
            f"expected exact identity {NAME} node and mesh")
    require(not any(k in root for k in ("matrix", "skin", "children", "camera")) and
            root.get("translation", [0, 0, 0]) == [0, 0, 0] and
            root.get("rotation", [0, 0, 0, 1]) == [0, 0, 0, 1] and
            root.get("scale", [1, 1, 1]) == [1, 1, 1], "raw node transform is not identity")
    materials = doc["materials"]
    require(materials, "no material swatches")
    for swatch in materials:
        pbr = swatch["pbrMetallicRoughness"]
        rgba = pbr["baseColorFactor"]
        require(swatch.get("alphaMode", "OPAQUE") == "OPAQUE" and len(rgba) == 4
                and all(math.isfinite(v) and 0 <= v <= 1 for v in rgba) and rgba[3] >= .999,
                "expected opaque materials")
        require(.85 <= pbr.get("roughnessFactor", 1.) <= 1. and 0. <= pbr.get("metallicFactor", 1.) <= .05
                and swatch.get("emissiveFactor", [0, 0, 0]) == [0, 0, 0], "expected matte nonemissive swatches")
    faces, names = [], []
    for prim in mesh["primitives"]:
        require(prim.get("mode", 4) == 4 and not prim.get("targets") and "COLOR_0" not in prim["attributes"],
                "only unrigged static triangles without vertex colors")
        pos = _vectors(doc, binary, prim["attributes"]["POSITION"], "VEC3", {5126: "f"})
        idx = _vectors(doc, binary, prim["indices"], "SCALAR", {5121: "B", 5123: "H", 5125: "I"})
        require(len(idx) % 3 == 0 and {i[0] for i in idx} == set(range(len(pos)))
                and all(math.isfinite(n) for v in pos for n in v), "invalid or orphan source vertices")
        verts = [tuple(round(x, 6) for x in pos[i[0]]) for i in idx]
        faces.extend(zip(verts[::3], verts[1::3], verts[2::3]))
        names.extend([materials[prim["material"]]["name"]] * (len(verts) // 3))
    require(0 < len(faces) <= MAX_TRIANGLES, "source must contain 1–550 triangles")
    verts, solid = mesh_solid(faces)
    axes = list(zip(*verts))
    low, high = tuple(map(min, axes)), tuple(map(max, axes))
    require(all(abs(a - b) <= 1e-5 for a, b in zip(low, (-.085, 0., -.095))) and
            all(abs(a - b) <= 1e-5 for a, b in zip(high, (.085, .42, .095))),
            f"source geometry outside centered grounded envelope: {low}, {high}")
    return blob, {"sha256": hashlib.sha256(blob).hexdigest(), "bytes": len(blob), "materials": len(materials),
                  "low": low, "high": high, "shell": solid, "features": features(faces, names)}


def verify_native(blob, info, args):
    exe = shutil.which(os.path.expanduser(args.godot))
    require(exe is not None, "Godot 4.7.2 not found; use --godot")
    with tempfile.TemporaryDirectory(prefix="vac-trouser-leg-import-") as tmp:
        root = Path(tmp)
        project = root / "project"
        project.mkdir()
        (project / "project.godot").write_text(PROJECT.replace("Áo nâu VAC", NAME), encoding="utf-8")
        (project / MODEL).write_bytes(blob)
        # The checked-in shirt smoke is already an isolated generic import
        # contract (one mesh, transparent/roughness/shape, scene extras). Adapt
        # its constants, not its raw geometry or placket checks.
        native = NATIVE_CHECK
        for a, b in (("0.52, 0.52, 0.35", SHAPE), ("650", str(MAX_TRIANGLES)),
                     ("0.003", "0.0001"), ("FarmerWorkShirt", NAME),
                     ("FARMER_WORK_SHIRT", "FARMER_TROUSER_LEG"),
                     ("farmer_work_shirt.glb", MODEL)):
            require(a in native, f"shirt native contract changed at placeholder: {a}")
            native = native.replace(a, b)
        (project / "verify.gd").write_text(native, encoding="utf-8")
        env = dict(os.environ)
        for key in ("XDG_CACHE_HOME", "XDG_CONFIG_HOME", "XDG_DATA_HOME"):
            env[key] = str(root / key)
        env["VAC_WORK_SHIRT_RAW_TRIANGLES"] = str(info["shell"]["triangles"])
        env["VAC_WORK_SHIRT_RAW_MATERIALS"] = str(info["materials"])
        cmd = [str(Path(exe).resolve()), "--headless", "--path", str(project)]
        run([*cmd, "--editor", "--import"], env, args.logs_dir / "import.log" if args.logs_dir else None)
        run([*cmd, "--script", "res://verify.gd"], env,
            args.logs_dir / "instantiate.log" if args.logs_dir else None, "FARMER_TROUSER_LEG_IMPORT_SMOKE PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glb", type=Path)
    parser.add_argument("--godot", default=os.getenv("GODOT_BIN", "godot"))
    parser.add_argument("--logs-dir", type=Path)
    args = parser.parse_args()
    try:
        blob, info = inspect(args.glb)
        print("FARMER_TROUSER_LEG_RAW", json.dumps(info, sort_keys=True))
        if args.logs_dir:
            args.logs_dir.mkdir(parents=True, exist_ok=True)
            (args.logs_dir / "container.json").write_text(json.dumps(info, sort_keys=True) + "\n", encoding="utf-8")
        verify_native(blob, info, args)
        return 0
    except (OSError, ValueError, TypeError, AttributeError, KeyError, IndexError, struct.error, subprocess.SubprocessError) as error:
        print(f"QA_FAIL {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
