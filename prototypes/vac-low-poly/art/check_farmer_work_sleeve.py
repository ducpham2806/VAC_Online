#!/usr/bin/env python3
"""Check a standalone VAC work-sleeve mesh, then cold-import in a disposable Godot project."""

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

from check_farmer_conical_hat import cavity_levels
from check_farmer_work_shirt import (
    NATIVE_CHECK, PROJECT, _cross, _dot, _reached, _sub, _vectors,
    has_external_uri, require, run,
)


NAME = "FarmerWorkSleeve"
MAX_TRIANGLES = 1199
SHAPE = "0.18, 0.30, 0.18"
MODEL = "farmer_work_sleeve.glb"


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
    require(len(_reached(next(iter(neighbors)), neighbors)) == len(neighbors), "unexpected detached sleeve geometry")
    require(all(all(len(n) == 2 for n in link.values()) and len(_reached(next(iter(link)), link)) == len(link)
                for link in links.values()), "pinched nonmanifold vertex")
    require(len(neighbors) - len(edges) + len(faces) == 2 and volume > 1e-8,
            "expected one outward closed genus-zero shell with positive volume")
    return neighbors, {"vertices": len(neighbors), "edges": len(edges), "triangles": len(faces),
                       "signed_volume": round(volume, 8)}


def cuff_geometry(faces):
    """Distinguish an open concavity from a closed bottom disk or a hollow-looking swatch."""
    middle = ((0., 0.), (-.012, 0.), (.012, 0.), (0., -.012), (0., .012))
    annulus_radius = .055
    ring = ((-annulus_radius, 0.), (annulus_radius, 0.), (0., -annulus_radius), (0., annulus_radius))
    interior, outside = [], []
    for x, z in middle:
        heights = cavity_levels(faces, x, z)
        require(len(heights) == 2 and .048 <= heights[0] <= .065 and abs(heights[1] - .30) <= .002,
                f"center cuff ray {(x, z)} must enter a recessed cavity from Y=0 and hit Y≈.055: {heights}")
        interior.append({"xz": [x, z], "cavity_y": round(heights[0], 6), "top_y": round(heights[1], 6)})
    for x, z in ring:
        heights = cavity_levels(faces, x, z)
        require(len(heights) == 2 and abs(heights[0]) <= .001,
                f"cuff annulus ray {(x, z)} must hit a grounded rim before the shoulder: {heights}")
        outside.append({"xz": [x, z], "rim_y": round(heights[0], 6), "top_y": round(heights[1], 6)})
    return {"recess_rays": interior, "annulus_rays": outside}


def inspect(path):
    blob = path.read_bytes()
    require(28 <= len(blob) <= 120_000, "GLB payload is outside 28–120000 bytes")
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
            "standalone sleeve must have no images, textures, rig, animation or camera")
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
    faces = []
    for prim in mesh["primitives"]:
        require(prim.get("mode", 4) == 4 and not prim.get("targets") and "COLOR_0" not in prim["attributes"],
                "only unrigged static triangles without vertex colors")
        pos = _vectors(doc, binary, prim["attributes"]["POSITION"], "VEC3", {5126: "f"})
        idx = _vectors(doc, binary, prim["indices"], "SCALAR", {5121: "B", 5123: "H", 5125: "I"})
        require(len(idx) % 3 == 0 and {i[0] for i in idx} == set(range(len(pos)))
                and all(math.isfinite(n) for v in pos for n in v), "invalid or orphan source vertices")
        verts = [tuple(round(x, 6) for x in pos[i[0]]) for i in idx]
        faces.extend(zip(verts[::3], verts[1::3], verts[2::3]))
    require(0 < len(faces) <= MAX_TRIANGLES, "source must contain fewer than 1200 triangles")
    verts, solid = mesh_solid(faces)
    axes = list(zip(*verts))
    low, high = tuple(map(min, axes)), tuple(map(max, axes))
    require(all(abs(a - b) <= 1e-5 for a, b in zip(low, (-.09, 0., -.09))) and
            all(abs(a - b) <= 1e-5 for a, b in zip(high, (.09, .30, .09))),
            f"source geometry outside centered grounded envelope: {low}, {high}")
    return blob, {"sha256": hashlib.sha256(blob).hexdigest(), "bytes": len(blob), "materials": len(materials),
                  "low": low, "high": high, "shell": solid, "cuff": cuff_geometry(faces)}


def verify_native(blob, info, args):
    exe = shutil.which(os.path.expanduser(args.godot))
    require(exe is not None, "Godot 4.7.2 not found; use --godot")
    with tempfile.TemporaryDirectory(prefix="vac-work-sleeve-import-") as tmp:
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
                     ("FARMER_WORK_SHIRT", "FARMER_WORK_SLEEVE"),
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
            args.logs_dir / "instantiate.log" if args.logs_dir else None, "FARMER_WORK_SLEEVE_IMPORT_SMOKE PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glb", type=Path)
    parser.add_argument("--godot", default=os.getenv("GODOT_BIN", "godot"))
    parser.add_argument("--logs-dir", type=Path)
    args = parser.parse_args()
    try:
        blob, info = inspect(args.glb)
        print("FARMER_WORK_SLEEVE_RAW", json.dumps(info, sort_keys=True))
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
