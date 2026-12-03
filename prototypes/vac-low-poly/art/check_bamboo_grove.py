#!/usr/bin/env python3
"""Check Bamboo Grove's GLB geometry, then cold-import in Godot 4.7.2."""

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

from check_farm_boundary_tree import _box, _touches
from check_farmer_work_shirt import (
    NATIVE_CHECK, PROJECT, _cross, _dot, _reached, _sub, _vectors, require, run,
)


NAME = "BambooGrove"
MODEL = "bamboo_grove.glb"
LIMITS = (1.15, 2.35, 1.05)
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


def groups(faces, use_edges=False):
    """Group position-welded triangles; use shared edges for collar bands."""
    references = defaultdict(set)
    paths = []
    for i, (a, b, c) in enumerate(faces):
        keys = (tuple(sorted(e)) for e in ((a,b),(b,c),(c,a))) if use_edges else (a,b,c)
        paths.append(tuple(keys))
        for key in paths[-1]:
            references[key].add(i)
    remaining = set(range(len(faces)))
    while remaining:
        group, pending = [], [min(remaining)]
        remaining.remove(pending[0])
        while pending:
            i = pending.pop()
            group.append(i)
            for key in paths[i]:
                found = remaining & references[key]
                pending.extend(found)
                remaining -= found
        yield sorted(group)


def role(materials):
    names = set(materials)
    if all(n.startswith(("BambooCulm", "BambooNode")) for n in names) and any(n.startswith("BambooCulm") for n in names):
        return "culm"
    if all(n.startswith("BambooTwig") for n in names):
        return "twig"
    if all(n.startswith("BambooLeaf") for n in names):
        return "leaf"
    raise ValueError(f"cannot classify a welded shell from swatches {sorted(names)}")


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
    role_name = role(materials)
    info = {"role": role_name, "box": bounds, "triangles": len(faces),
            "edges": [(e,_box(e)) for e in directed if e[0] < e[1]],
            "faces": [(f,_box(f)) for f in faces]}
    if role_name == "culm":
        span = _sub(bounds[1], bounds[0])
        require(abs(bounds[0][1]) <= 1e-5 and span[1] >= 1.2 and 0 < max(span[0],span[2]) < .30,
                "every culm must be tall, slender and independently grounded")
        base = [p for p in neighbors if abs(p[1]) <= 1e-5]
        require(len(base) >= 4, "culm needs an actual rooted foot surface")
        info["base_xz"] = [round(sum(p[i] for p in base) / len(base), 6) for i in (0,2)]
        rings = [f for f, material in zip(faces, materials) if material.startswith("BambooNode")]
        collars, ridge_ratios = [], []
        for group in groups(rings, use_edges=True):
            ring_vertices = {p for i in group for p in rings[i]}
            collars.append(_box(ring_vertices))
            levels = sorted({p[1] for p in ring_vertices})
            require(len(levels) == 4, "expected four authored levels on each bamboo collar")
            width = []
            for y in levels:
                row = _box(p for p in ring_vertices if p[1] == y)
                width.append(max(_sub(row[1], row[0])[i] for i in (0,2)))
            shoulder = max(width[0], width[3])
            require(shoulder > 0, "collar must have thickness")
            ratio = min(width[1], width[2]) / shoulder
            require(ratio >= 1.15, f"collar lacks a geometric ridge: ratio {ratio:.5f} below 1.15")
            ridge_ratios.append((levels[0],round(ratio,5)))
        require(len(collars) >= 3, f"culm has only {len(collars)} distinct stitched bamboo collar bands")
        require(all(abs((c[1][1]-c[0][1])) > .0001 and (c[1][0]-c[0][0]) > .035 and
                    (c[1][2]-c[0][2]) > .035 for c in collars), "a collar does not wrap the culm")
        info["collars"] = sorted(collars, key=lambda band: band[0][1])
        info["ridge_ratios"] = [ratio for _, ratio in sorted(ridge_ratios)]
    return info


def assembly(faces, materials):
    shells = [shell([faces[i] for i in group], [materials[i] for i in group]) for group in groups(faces)]
    roles = {name: [i for i,s in enumerate(shells) if s["role"] == name] for name in ("culm", "twig", "leaf")}
    require(len(roles["culm"]) == 3, f"expected 3 real grounded culm shells, found {len(roles['culm'])}")
    roots = [shells[i]["base_xz"] for i in roles["culm"]]
    require(all(math.dist(a,b) > .05 for i,a in enumerate(roots) for b in roots[i+1:]),
            "culm roots are coincident or not visibly distinct")
    require(roles["twig"] and roles["leaf"], "expected both twig and leaf geometry")
    attached = {name: defaultdict(list) for name in ("twig", "leaf")}
    for role_name, parents in (("twig", roles["culm"]), ("leaf", roles["twig"])):
        for i in roles[role_name]:
            for j in parents:
                if _touches(shells[i], shells[j]):
                    attached[role_name][i].append(j)
        detached = set(roles[role_name]) - set(attached[role_name])
        require(not detached, f"floating {role_name} shells (no actual triangle crossings): {sorted(detached)}")
    require(set(roles["culm"]) == {p for links in attached["twig"].values() for p in links},
            "every culm should carry foliage via an attached twig")
    require(set(roles["twig"]) == {p for links in attached["leaf"].values() for p in links},
            "every twig should carry attached leaves")
    return {"shell_counts": {name: len(indices) for name,indices in roles.items()}, "culms": [
        {key: shells[i][key] for key in ("box","triangles","base_xz","collars","ridge_ratios")} for i in roles["culm"]],
        "contact_counts": {name: sum(map(len, links.values())) for name,links in attached.items()}}


def verify_raw(blob):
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
    require(labels and len(set(labels)) == len(labels), "expected distinct named materials")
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
    require(abs(low[1]) <= 1e-5 and all(0 < size <= limit+1e-5 for size,limit in zip(spans,LIMITS)),
            f"base must be Y=0 and inside {LIMITS}: {low} .. {high}")
    return {"sha256":hashlib.sha256(blob).hexdigest(),"bytes":len(blob),"low":low,"high":high,"spans":spans,
            "triangles":len(faces),"materials":len(swatches), **assembly(faces,materials)}


def verify_native(blob, info, args):
    exe = shutil.which(os.path.expanduser(args.godot))
    require(exe is not None, "Godot 4.7.2 missing; specify --godot")
    with tempfile.TemporaryDirectory(prefix="vac-bamboo-grove-") as tmp:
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
        native = native.replace("FARMER_WORK_SHIRT","BAMBOO_GROVE")
        (project / "verify.gd").write_text(native,encoding="utf-8")
        env = dict(os.environ)
        for key in ("XDG_CACHE_HOME","XDG_CONFIG_HOME","XDG_DATA_HOME"):
            env[key] = str(root/key)
        env["VAC_WORK_SHIRT_RAW_TRIANGLES"] = str(info["triangles"])
        env["VAC_WORK_SHIRT_RAW_MATERIALS"] = str(info["materials"])
        cmd = [str(Path(exe).resolve()),"--headless","--path",str(project)]
        log = lambda name: args.logs_dir/name if args.logs_dir else None
        run([*cmd,"--editor","--import"],env,log("import.log"))
        run([*cmd,"--script","res://verify.gd"],env,log("instance.log"),"BAMBOO_GROVE_IMPORT_SMOKE PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glb",type=Path)
    parser.add_argument("--godot",default=os.getenv("GODOT_BIN","godot"))
    parser.add_argument("--logs-dir",type=Path)
    args = parser.parse_args()
    try:
        blob = args.glb.read_bytes()
        info = verify_raw(blob)
        print("BAMBOO_GROVE_RAW",json.dumps(info, sort_keys=True),flush=True)
        if args.logs_dir:
            args.logs_dir.mkdir(parents=True,exist_ok=True)
        verify_native(blob,info,args)
        return 0
    except (OSError,ValueError,TypeError,AttributeError,KeyError,IndexError,struct.error,subprocess.SubprocessError) as error:
        print(f"QA_FAIL {error}",file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
