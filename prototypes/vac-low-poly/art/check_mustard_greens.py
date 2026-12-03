#!/usr/bin/env python3
"""Check the Mustard Greens GLB geometry, then cold-import in Godot 4.7.2."""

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
    NATIVE_CHECK, PROJECT, _cross, _dot, _reached, _sub, _vectors, require, run,
)


NAME = "MustardGreens"
MODEL = "mustard_greens.glb"
MIN_SPANS = (.40, .30, .40)
MAX_SPANS = (.65, .52, .65)
MAX_BYTES = 140_000
CENTRE_TOLERANCE = .025
ROOT_JUNCTION_MAX_Y = .08
BUDGET = 1800


def has_uri(value):
    if isinstance(value, dict):
        return any(key.lower() == "uri" or has_uri(item) for key, item in value.items())
    if isinstance(value, list):
        return any(map(has_uri, value))
    return False


def unpack(blob):
    require(len(blob) >= 28 and struct.unpack_from("<4sII", blob) == (b"glTF", 2, len(blob)), "incomplete GLB v2")
    size, kind = struct.unpack_from("<I4s", blob, 12)
    require(kind == b"JSON" and size % 4 == 0 and size <= len(blob) - 28, "invalid GLB JSON chunk")
    stride, kind = struct.unpack_from("<I4s", blob, 20 + size)
    require(kind == b"BIN\0" and stride % 4 == 0 and 28 + size + stride == len(blob), "invalid GLB binary chunk")
    return json.loads(blob[20:20+size]), blob[28+size:]


def groups(faces):
    """Collect shells across shared exported positions, even across materials."""
    references = defaultdict(set)
    for index, face in enumerate(faces):
        for point in face:
            references[point].add(index)
    remaining = set(range(len(faces)))
    while remaining:
        group, pending = [], [min(remaining)]
        remaining.remove(pending[0])
        while pending:
            index = pending.pop()
            group.append(index)
            for point in faces[index]:
                found = remaining & references[point]
                pending.extend(found)
                remaining -= found
        yield sorted(group)


def material_role(name):
    if name.startswith("MustardLeaf"):
        return "blade"
    if name.startswith("MustardRib"):
        return "rib"
    if name == "MustardPetiole":
        return "petiole"
    raise ValueError(f"unexpected mustard swatch: {name}")


def edge_contact(start, end, triangle):
    """Actual noncoplanar edge/face intersection at its original height."""
    a, b, c = triangle
    ray = _sub(end, start)
    e1, e2 = _sub(b, a), _sub(c, a)
    cross = _cross(ray, e2)
    det = _dot(e1, cross)
    if abs(det) <= 1e-10:
        return None
    core = _sub(start, a)
    tail = _cross(core, e1)
    u, v, t = _dot(core, cross)/det, _dot(ray, tail)/det, _dot(e2, tail)/det
    if min(u, v, 1-u-v, t, 1-t) < -1e-7:
        return None
    y = start[1] + t*ray[1]
    return y if .00001 < y < ROOT_JUNCTION_MAX_Y else None


def basal_touches(a, b):
    for first, second in ((a,b),(b,a)):
        for edge, edge_box in first["root_edges"]:
            for face, face_box in second["root_faces"]:
                if _overlap(edge_box, face_box) and edge_contact(*edge, face) is not None:
                    return True
    return False


def shell(faces, materials):
    directed, neighbors = Counter(), defaultdict(set)
    for a, b, c in faces:
        directed.update(((a,b),(b,c),(c,a)))
        for u, v, w in ((a,b,c),(b,c,a),(c,a,b)):
            neighbors[u].add((v,w))
    require(all(n == 1 and directed[(b,a)] == 1 for (a,b), n in directed.items()),
            "shell is not closed with consistently oriented edges")
    for pairs in neighbors.values():
        links = defaultdict(set)
        for a, b in pairs:
            links[a].add(b)
            links[b].add(a)
        require(all(len(link) == 2 for link in links.values()) and len(_reached(next(iter(links)), links)) == len(links),
                "welded vertex is not a continuous manifold")
    volume = sum(_dot(a, _cross(b,c)) for a,b,c in faces) / 6.
    require(volume > 1e-9, "shell must have positive outward volume")
    bounds = _box(neighbors)
    roots = [point for point in neighbors if abs(point[1]) <= 1e-5]
    require(abs(bounds[0][1]) <= 1e-5 and bounds[1][1] > .15 and len(roots) >= 4,
            "each leaf/petiole shell must have a distinct, substantial grounded foot")
    origin = tuple(sum(point[axis] for point in roots) / len(roots) for axis in (0,2))
    require(math.hypot(*origin) < .04, "petiole foot is outside the central root cluster")
    roles = [material_role(name) for name in materials]
    require(set(roles) == {"blade","rib","petiole"}, "each closed leaf must have actual blade, rib and petiole geometry")
    points = {role: {p for f,mat in zip(faces,roles) if mat == role for p in f}
              for role in ("blade","rib","petiole")}
    require(sum(role == "blade" for role in roles) >= 16, "too little actual broad lamina geometry")
    require(set(roots) <= points["petiole"] and max(p[1] for p in points["rib"]) >= .12,
            "pale rib must reach the leaf and the petiole must form its grounded foot")
    reach, tip = max((math.dist(origin, (p[0], p[2])),p) for p in points["blade"])
    require(reach >= .07, "leaf blade does not spread out of the rosette")
    # True projected width orthogonal to the radial leaf direction, not the
    # combined rosette AABB and not an authored/material label alone.
    axis = (-(tip[2]-origin[1])/reach,(tip[0]-origin[0])/reach)
    def width(vertices):
        projected = [_dot(axis,(p[0],p[2])) for p in vertices]
        return max(projected)-min(projected)
    blade_width = width(points["blade"])
    foot_width = width(roots)
    require(blade_width > .045 and 0 < foot_width < blade_width / 2,
            f"leaf blade is not broad compared with its foot: {blade_width:.6f} / {foot_width:.6f}")
    require(len(points["blade"] & points["rib"]) >= 4 and len(points["petiole"] & points["rib"]) >= 2,
            "blade, rib and root swatches must also share actual welded vertices")
    return {
        "root_edges":[(e,_box(e)) for e in directed if e[0] < e[1] and min(p[1] for p in e) < ROOT_JUNCTION_MAX_Y],
        "root_faces":[(f,_box(f)) for f in faces if min(p[1] for p in f) < ROOT_JUNCTION_MAX_Y],
        "base_xz":tuple(round(n,6) for n in origin), "tip_xyz":tip, "triangles":len(faces),
        "foot_width":round(foot_width,6), "blade_width":round(blade_width,6), "max_y":bounds[1][1],
    }


def assembly(faces, materials):
    shells = [shell([faces[i] for i in group],[materials[i] for i in group]) for group in groups(faces)]
    require(7 <= len(shells) <= 9, f"expected 7–9 continuous grounded rosette leaves, got {len(shells)}")
    require(len({item["base_xz"] for item in shells}) == len(shells), "two petiole feet coincide")
    require(len({item["tip_xyz"] for item in shells}) == len(shells), "two leaf distal witnesses coincide")
    joins = defaultdict(set)
    for i, a in enumerate(shells):
        for j in range(i+1,len(shells)):
            if basal_touches(a,shells[j]):
                joins[i].add(j)
                joins[j].add(i)
    require(len(_reached(0,joins)) == len(shells),
            f"petiole feet do not form a physically intersecting grounded rosette: root links {dict(joins)}")
    return {"shells":len(shells), "basal_contact_pairs":sum(map(len,joins.values()))//2,
            "leaves":[{k:v for k,v in item.items() if k not in {"root_edges","root_faces"}} for item in shells]}


def verify_raw(blob):
    require(len(blob) <= MAX_BYTES, f"asset exceeds {MAX_BYTES} B")
    doc, binary = unpack(blob)
    require(doc.get("asset", {}).get("version") == "2.0" and not has_uri(doc), "not self-contained GLB v2 (URI present)")
    require(len(doc["buffers"]) == 1 and 0 <= len(binary)-doc["buffers"][0]["byteLength"] <= 3, "invalid embedded buffer")
    require(not any(doc.get(key) for key in ("images","textures","skins","animations","cameras","extensions","extras")),
            "GLB has unexpected images, textures, rig, animation, camera or extras")
    require(set(doc.get("extensionsUsed",())) <= {"KHR_materials_specular"} and not doc.get("extensionsRequired"),
            "unexpected extension")
    require(doc.get("scene",0) == 0 and len(doc["scenes"]) == 1 and doc["scenes"][0]["nodes"] == [0]
            and len(doc["nodes"]) == len(doc["meshes"]) == 1, "expected exactly one standalone scene/node/mesh")
    node, mesh = doc["nodes"][0], doc["meshes"][0]
    require(node.get("name") == mesh.get("name") == NAME and node.get("mesh") == 0, "unexpected node/mesh identity name")
    require(not any(k in node for k in ("matrix","children","skin","extras","extensions","camera","weights"))
            and node.get("translation",[0,0,0]) == [0,0,0] and node.get("rotation",[0,0,0,1]) == [0,0,0,1]
            and node.get("scale",[1,1,1]) == [1,1,1], "node pivot must be an identity transform")
    swatches = doc["materials"]
    labels = [swatch["name"] for swatch in swatches]
    require(3 <= len(labels) <= 9 and len(set(labels)) == len(labels), "expected a compact named matte palette")
    require({material_role(label) for label in labels} == {"blade","rib","petiole"}, "missing expected leaf/petiole/rib palette")
    for swatch in swatches:
        pbr = swatch["pbrMetallicRoughness"]
        rgba = pbr["baseColorFactor"]
        require(swatch.get("alphaMode","OPAQUE") == "OPAQUE" and len(rgba) == 4
                and all(math.isfinite(v) and 0<=v<=1 for v in rgba) and rgba[3]>=.999
                and .85<=pbr.get("roughnessFactor",1.)<=1 and 0<=pbr.get("metallicFactor",1.)<=.05
                and swatch.get("emissiveFactor",[0,0,0]) == [0,0,0], "materials must be opaque, matte and unlit by emission")
    faces, materials = [], []
    for prim in mesh["primitives"]:
        require(prim.get("mode",4) == 4 and not prim.get("targets")
                and set(prim["attributes"]) <= {"POSITION","NORMAL","TEXCOORD_0"}, "expected unrigged static triangles")
        positions = _vectors(doc,binary,prim["attributes"]["POSITION"],"VEC3",{5126:"f"})
        indices = _vectors(doc,binary,prim["indices"],"SCALAR",{5121:"B",5123:"H",5125:"I"})
        require(len(indices)%3==0 and {i[0] for i in indices} == set(range(len(positions)))
                and all(math.isfinite(v) for point in positions for v in point), "invalid positions, orphan vertices or indices")
        vertices = [tuple(round(v,6) for v in positions[i[0]]) for i in indices]
        triangles = list(zip(vertices[::3],vertices[1::3],vertices[2::3]))
        for a,b,c in triangles:
            cross = _cross(_sub(b,a),_sub(c,a))
            require(_dot(cross,cross)>1e-15, "degenerate triangle")
        require(0 <= prim["material"] < len(swatches), "mesh references an invalid material")
        faces.extend(triangles)
        materials.extend([labels[prim["material"]]]*len(triangles))
    require(0<len(faces)<=BUDGET, f"must contain 1–{BUDGET} triangles")
    require(len({tuple(sorted(f)) for f in faces}) == len(faces), "duplicate triangle")
    require(set(labels) == set(materials), "unused material")
    low, high = _box(v for f in faces for v in f)
    spans = _sub(high,low)
    require(abs(low[1]) <= 1e-5 and all(a-1e-5 <= size <= b+1e-5 for a, size, b in zip(MIN_SPANS, spans, MAX_SPANS)),
            f"base must be Y=0 and span within {MIN_SPANS} .. {MAX_SPANS}: {low} .. {high}")
    require(all(abs((low[i]+high[i])/2) <= CENTRE_TOLERANCE for i in (0,2)), "horizontal envelope is off-center")
    return {"sha256":hashlib.sha256(blob).hexdigest(),"bytes":len(blob),"low":low,"high":high,"spans":spans,
            "triangles":len(faces),"materials":len(swatches), **assembly(faces,materials)}


def verify_native(blob, info, args):
    exe = shutil.which(os.path.expanduser(args.godot))
    require(exe is not None, "Godot 4.7.2 missing; specify --godot")
    with tempfile.TemporaryDirectory(prefix="vac-mustard-greens-") as tmp:
        root = Path(tmp)
        project = root / "project"
        project.mkdir()
        (project / MODEL).write_bytes(blob)
        (project / "project.godot").write_text(PROJECT.replace("Áo nâu VAC",NAME),encoding="utf-8")
        native = NATIVE_CHECK
        center = [(a+b)/2 for a,b in zip(info["low"],info["high"])]
        for a,b in (("0.52, 0.52, 0.35",", ".join(str(v) for v in info["spans"])),("650",str(BUDGET)),
                    ("0.003","0.0001"),("farmer_work_shirt.glb",MODEL),("FarmerWorkShirt",NAME),
                    ("absf(center.x) <= SIZE_EPSILON and absf(center.z) <= SIZE_EPSILON",
                     f"absf(center.x-({center[0]})) <= SIZE_EPSILON and absf(center.z-({center[2]})) <= SIZE_EPSILON")):
            require(a in native, f"native template changed at {a}")
            native = native.replace(a,b)
        native = native.replace("FARMER_WORK_SHIRT","MUSTARD_GREENS")
        (project / "verify.gd").write_text(native,encoding="utf-8")
        env = dict(os.environ)
        for key in ("XDG_CACHE_HOME","XDG_CONFIG_HOME","XDG_DATA_HOME"):
            env[key] = str(root/key)
        env["VAC_WORK_SHIRT_RAW_TRIANGLES"] = str(info["triangles"])
        env["VAC_WORK_SHIRT_RAW_MATERIALS"] = str(info["materials"])
        cmd = [str(Path(exe).resolve()),"--headless","--path",str(project)]
        log = lambda name: args.logs_dir/name if args.logs_dir else None
        run([*cmd,"--editor","--import"],env,log("import.log"))
        run([*cmd,"--script","res://verify.gd"],env,log("instance.log"),"MUSTARD_GREENS_IMPORT_SMOKE PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glb",type=Path)
    parser.add_argument("--godot",default=os.getenv("GODOT_BIN","godot"))
    parser.add_argument("--logs-dir",type=Path)
    args = parser.parse_args()
    try:
        blob = args.glb.read_bytes()
        info = verify_raw(blob)
        print("MUSTARD_GREENS_RAW",json.dumps(info, sort_keys=True),flush=True)
        if args.logs_dir:
            args.logs_dir.mkdir(parents=True,exist_ok=True)
        verify_native(blob,info,args)
        return 0
    except (OSError,ValueError,TypeError,AttributeError,KeyError,IndexError,struct.error,subprocess.SubprocessError) as error:
        print(f"QA_FAIL {error}",file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
