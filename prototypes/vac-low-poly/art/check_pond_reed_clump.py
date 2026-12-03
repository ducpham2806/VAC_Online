#!/usr/bin/env python3
"""Check a standalone VAC pond reed clump, then cold-import in a disposable Godot project."""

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

from check_farm_boundary_tree import _box, _overlap
from check_farmer_work_shirt import (
    NATIVE_CHECK, PROJECT, _cross, _dot, _reached, _sub, _vectors,
    has_external_uri, require, run,
)


NAME = "PondReedClump"
MAX_TRIANGLES = 599
MODEL = "pond_reed_clump.glb"


def convex_area(points):
    """Projected XZ convex area from a triangulated horizontal reed section."""
    points = sorted(set((round(x, 8), round(z, 8)) for x, z in points))
    if len(points) < 3:
        return 0.
    def turn(a, b, c):
        return (b[0]-a[0]) * (c[1]-a[1]) - (b[1]-a[1]) * (c[0]-a[0])
    def half(seq):
        hull = []
        for p in seq:
            while len(hull) >= 2 and turn(*hull[-2:], p) <= 0:
                hull.pop()
            hull.append(p)
        return hull[:-1]
    hull = half(points) + half(reversed(points))
    return abs(sum(a[0]*b[1] - a[1]*b[0] for a, b in zip(hull, hull[1:] + hull[:1]))) / 2.


def section_area(faces, y):
    points = []
    for a, b, c in faces:
        for u, v in ((a, b), (b, c), (c, a)):
            if min(u[1], v[1]) < y < max(u[1], v[1]):
                t = (y-u[1]) / (v[1]-u[1])
                points.append((u[0]+(v[0]-u[0])*t, u[2]+(v[2]-u[2])*t))
    return convex_area(points)


TIPS = {"A": (-.046, .542, -.092), "B": (-.198, .396, .064),
        "C": (.198, .419, .066), "D": (.054, .365, .162), "E": (.082, .466, -.151)}


def blade_witness(label, vertices, faces, names, links, edges):
    low, high = min(v[1] for v in vertices), max(v[1] for v in vertices)
    volume = sum(_dot(a, _cross(b, c)) / 6. for a, b, c in faces)
    require(len(vertices) - edges + len(faces) == 2 and volume > 1e-8,
            f"reed blade {label} must be a closed genus-zero shell with positive volume")
    require(abs(low) <= 1e-5 and high - low >= .17, f"reed blade {label} lacks a rooted, tall silhouette")
    roots = [v for v in vertices if abs(v[1]) <= 1e-5]
    root_area = section_area(faces, .07 * (high - low))
    require(root_area > .000015 and len(roots) >= 4, f"reed blade {label} has no measurable rooted thickness")
    target = TIPS[label]
    reaches = [v for v in vertices if math.dist(v, target) <= .001]
    require(len(reaches) == 1, f"reed blade {label} lacks a unique distal tip around {target}")
    apex = reaches[0]
    rim = links[apex]
    tagged = sum(apex in face and mat == "ReedTip" for face, mat in zip(faces, names))
    require(len(rim) == 8 and tagged >= 4, f"reed blade {label} lacks a distinct tip cap and swatch")
    span_root = max(math.dist(a, b) for a in roots for b in roots)
    span_tip = max(math.dist(a, b) for a in rim for b in rim)
    require(0 < span_tip < .75 * span_root,
            f"reed blade {label} lacks a narrowing tip: last ring diameter {span_tip} vs root {span_root}")
    center = tuple(round(sum(v[axis] for v in roots) / len(roots), 6) for axis in (0, 2))
    return {"blade": label, "root_xz": center, "floor_y": low, "top_y": high, "distal_xyz": apex,
            "root_section_area": round(root_area, 8), "root_diameter": round(span_root, 6),
            "distal_ring_diameter": round(span_tip, 6), "faces": len(faces), "volume": round(volume, 8)}


def contact_y(start, end, triangle):
    """Intersection of an actual edge and another blade triangle, if noncoplanar."""
    a, b, c = triangle
    ray, e1, e2 = _sub(end, start), _sub(b, a), _sub(c, a)
    cross = _cross(ray, e2)
    det = _dot(e1, cross)
    if abs(det) <= 1e-10:
        return None
    core = _sub(start, a)
    delta = _cross(core, e1)
    u, v, t = _dot(core, cross) / det, _dot(ray, delta) / det, _dot(e2, delta) / det
    if min(u, v, 1. - u - v, t, 1. - t) < -1e-7:
        return None
    return start[1] + t * ray[1]


def basal_crossings(first, second):
    candidates = [[(f, _box(f)) for f in shell if min(v[1] for v in f) < .08]
                  for shell in (first, second)]
    heights = []
    for a, box_a in candidates[0]:
        for b, box_b in candidates[1]:
            if not _overlap(box_a, box_b):
                continue
            for seg, target in ((a, b), (b, a)):
                for u, v in zip(seg, seg[1:] + seg[:1]):
                    y = contact_y(u, v, target)
                    if y is not None and .00001 < y < .08:
                        heights.append(round(y, 6))
    return sorted(set(heights))


def mesh_solid(faces, materials):
    """Prove five separate outward manifolds and real above-ground tuft junctions."""
    edges, directed = Counter(), Counter()
    neighbors = defaultdict(set)
    links = defaultdict(lambda: defaultdict(set))
    seen = set()
    for a, b, c in faces:
        key = tuple(sorted((a, b, c)))
        normal = _cross(_sub(b, a), _sub(c, a))
        require(key not in seen and _dot(normal, normal) > 1e-14, "duplicate or degenerate triangle")
        seen.add(key)
        for u, v, w in ((a, b, c), (b, c, a), (c, a, b)):
            edges[tuple(sorted((u, v)))] += 1
            directed[(u, v)] += 1
            neighbors[u].add(v)
            neighbors[v].add(u)
            links[u][v].add(w)
            links[u][w].add(v)
    require(all(n == 2 for n in edges.values()), "not watertight: a welded edge does not have two faces")
    require(all(directed[(a, b)] == directed[(b, a)] == 1 for a, b in edges), "inconsistent face orientation")
    require(all(all(len(n) == 2 for n in link.values()) and len(_reached(next(iter(link)), link)) == len(link)
                for link in links.values()), "pinched nonmanifold vertex")
    remaining = set(neighbors)
    components = []
    while remaining:
        verts = _reached(min(remaining), neighbors)
        remaining -= verts
        components.append(verts)
    require(len(components) == 5, f"expected exactly five separately welded blade shells; found {len(components)}")

    by_blade, shapes = {}, {}
    palette = {"ReedBlade" + suffix for suffix in TIPS}
    for verts in components:
        selected = [(face, mat) for face, mat in zip(faces, materials) if face[0] in verts]
        ascribed = {mat for _, mat in selected} & palette
        require(len(ascribed) == 1, "a shell must belong to one named ReedBladeA–E")
        label = next(iter(ascribed))[-1]
        require(label not in by_blade, f"duplicate named blade {label}")
        blade_faces = [face for face, _ in selected]
        shapes[label] = blade_witness(label, verts, blade_faces, [mat for _, mat in selected], neighbors,
                                      sum(a in verts for a, _ in edges))
        by_blade[label] = blade_faces
    require(set(shapes) == set(TIPS), "missing blade identity")
    require(len({blade["root_xz"] for blade in shapes.values()}) == 5, "two blades share the same root center")
    joins = {label: basal_crossings(by_blade["A"], by_blade[label]) for label in "BCDE"}
    require(all(joins.values()),
            f"each blade must meet central A through actual noncoplanar basal triangle crossings: {joins}")
    return neighbors, {"vertices": len(neighbors), "edges": len(edges), "triangles": len(faces),
                       "blades": shapes, "basal_crossing_heights_y": joins}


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
            "standalone reed clump must have no images, textures, rig, animation or camera")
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
    require(0 < len(faces) <= MAX_TRIANGLES, "source must contain fewer than 600 triangles")
    verts, solid = mesh_solid(faces, names)
    axes = list(zip(*verts))
    low, high = tuple(map(min, axes)), tuple(map(max, axes))
    spans = _sub(high, low)
    require(abs(low[1]) <= 1e-5 and all(0 < span <= limit + 1e-5 for span, limit in zip(spans, (.45,.58,.35))),
            f"source geometry outside grounded allowed envelope: {low}, {high}")
    return blob, {"sha256": hashlib.sha256(blob).hexdigest(), "bytes": len(blob), "materials": len(materials),
                  "low": low, "high": high, "span": spans, "shell": solid}


def verify_native(blob, info, args):
    exe = shutil.which(os.path.expanduser(args.godot))
    require(exe is not None, "Godot 4.7.2 not found; use --godot")
    with tempfile.TemporaryDirectory(prefix="vac-pond-reeds-import-") as tmp:
        root = Path(tmp)
        project = root / "project"
        project.mkdir()
        (project / "project.godot").write_text(PROJECT.replace("Áo nâu VAC", NAME), encoding="utf-8")
        (project / MODEL).write_bytes(blob)
        # The checked-in shirt smoke is already an isolated generic import
        # contract (one mesh, transparent/roughness/shape, scene extras). Adapt
        # its constants, not its raw geometry or placket checks.
        native = NATIVE_CHECK
        for a, b in (("0.52, 0.52, 0.35", ", ".join(str(v) for v in info["span"])), ("650", str(MAX_TRIANGLES)),
                     ("0.003", "0.0001"), ("FarmerWorkShirt", NAME),
                     ("FARMER_WORK_SHIRT", "POND_REED_CLUMP"),
                     ("farmer_work_shirt.glb", MODEL)):
            require(a in native, f"shirt native contract changed at placeholder: {a}")
            native = native.replace(a, b)
        center_check = 'absf(center.x) <= SIZE_EPSILON and absf(center.z) <= SIZE_EPSILON'
        center = [(a+b)/2. for a, b in zip(info["low"], info["high"])]
        require(center_check in native, "shirt native center contract changed")
        native = native.replace(center_check,
            f"absf(center.x - ({center[0]})) <= SIZE_EPSILON and absf(center.z - ({center[2]})) <= SIZE_EPSILON")
        (project / "verify.gd").write_text(native, encoding="utf-8")
        env = dict(os.environ)
        for key in ("XDG_CACHE_HOME", "XDG_CONFIG_HOME", "XDG_DATA_HOME"):
            env[key] = str(root / key)
        env["VAC_WORK_SHIRT_RAW_TRIANGLES"] = str(info["shell"]["triangles"])
        env["VAC_WORK_SHIRT_RAW_MATERIALS"] = str(info["materials"])
        cmd = [str(Path(exe).resolve()), "--headless", "--path", str(project)]
        run([*cmd, "--editor", "--import"], env, args.logs_dir / "import.log" if args.logs_dir else None)
        run([*cmd, "--script", "res://verify.gd"], env,
            args.logs_dir / "instantiate.log" if args.logs_dir else None, "POND_REED_CLUMP_IMPORT_SMOKE PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glb", type=Path)
    parser.add_argument("--godot", default=os.getenv("GODOT_BIN", "godot"))
    parser.add_argument("--logs-dir", type=Path)
    args = parser.parse_args()
    try:
        blob, info = inspect(args.glb)
        print("POND_REED_CLUMP_RAW", json.dumps(info, sort_keys=True))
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
