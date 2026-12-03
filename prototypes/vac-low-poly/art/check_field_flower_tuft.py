#!/usr/bin/env python3
"""Check Field Flower Tuft's GLB geometry, then cold-import in Godot 4.7.2."""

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


NAME = "FieldFlowerTuft"
MODEL = "field_flower_tuft.glb"
MIN_SPANS = (.42, .35, .36)
MAX_SPANS = (.65, .60, .60)
MAX_BYTES = 140_000
CENTRE_TOLERANCE = .02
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


MATERIAL_ROLES = {
    "FieldStem": "stem", "FieldStemLight": "stem",
    "FieldLeaf": "leaf", "FieldLeafShade": "leaf",
    "PetalCream": "petal", "PetalWarm": "petal",
    "FlowerHoney": "disk", "FlowerHoneyShade": "disk",
}


def role(materials):
    roles = {MATERIAL_ROLES[name] for name in materials}
    # One closed flower head deliberately contains a green calyx portion.
    if roles == {"stem","disk"}:
        return "disk"
    require(len(roles) == 1, f"mixed flower-part materials in one closed shell: {sorted(set(materials))}")
    return next(iter(roles))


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
    if role_name == "disk":
        require(bounds[0][1] > .20, "flower head/calyx must lie above the stem base")
    if role_name == "stem":
        require(abs(bounds[0][1]) <= 1e-5 and bounds[1][1] > .20,
                "every stem must have a substantial independently grounded root-to-tip silhouette")
        base = [point for point in neighbors if abs(point[1]) <= 1e-5]
        require(len(base) >= 4, "stem needs an actual rooted foot surface")
        info["base_xz"] = [round(sum(point[axis] for point in base) / len(base), 6) for axis in (0, 2)]
    return info


def assembly(faces, materials):
    shells = [shell([faces[i] for i in group], [materials[i] for i in group]) for group in groups(faces)]
    roles = {name: [i for i, part in enumerate(shells) if part["role"] == name]
             for name in ("stem", "disk", "petal", "leaf")}
    counts = {name: len(indices) for name, indices in roles.items()}
    require(counts == {"stem": 3, "disk": 3, "petal": 18, "leaf": 6},
            f"expected 3 stems, 3 disks, 18 petals and 6 leaves: {counts}")
    roots = [shells[i]["base_xz"] for i in roles["stem"]]
    require(all(math.dist(a, b) > .002 for i, a in enumerate(roots) for b in roots[i+1:]),
            "stem roots are coincident")

    disk_centers = [[(shells[i]["box"][0][axis]+shells[i]["box"][1][axis])/2 for axis in (0,2)] for i in roles["disk"]]
    require(all(math.dist(a, b) > .10 for i, a in enumerate(disk_centers) for b in disk_centers[i+1:]),
            "three flower heads must be spatially distinct")
    stem_links = defaultdict(set)
    for i, a in enumerate(roles["stem"]):
        for b in roles["stem"][i+1:]:
            if _touches(shells[a], shells[b]):
                stem_links[a].add(b)
                stem_links[b].add(a)
    require(len(_reached(roles["stem"][0],stem_links)) == 3, "grounded stems do not physically meet into one tuft")

    parent_map = {}
    for child_role, parent_role, expectation in (("disk", "stem", 1), ("petal", "disk", 6), ("leaf", "stem", 2)):
        attached = defaultdict(list)
        for child in roles[child_role]:
            candidates = [parent for parent in roles[parent_role] if _touches(shells[child], shells[parent])]
            require(len(candidates) == 1,
                    f"{child_role} shell {child} must meet exactly one {parent_role} by triangle crossing; got {candidates}")
            attached[candidates[0]].append(child)
        require(all(len(attached[parent]) == expectation for parent in roles[parent_role]),
                f"each {parent_role} must carry {expectation} separate {child_role} shells")
        parent_map[child_role] = attached

    return {"shell_counts": counts, "stem_contact_pairs": sum(map(len,stem_links.values()))//2, "flowers": [
        {"stem_root_xz": shells[stem]["base_xz"], "stem_height": shells[stem]["box"][1][1],
         "disk_bounds": shells[disk]["box"], "attached_petals": len(parent_map["petal"][disk]),
         "attached_leaves": len(parent_map["leaf"][stem])}
        for stem in roles["stem"] for disk in parent_map["disk"][stem]
    ]}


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
    require(set(labels) == set(MATERIAL_ROLES) and len(labels) == len(MATERIAL_ROLES),
            "expected eight distinct named opaque flower-part materials")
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
    with tempfile.TemporaryDirectory(prefix="vac-field-flower-tuft-") as tmp:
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
        native = native.replace("FARMER_WORK_SHIRT","FIELD_FLOWER_TUFT")
        (project / "verify.gd").write_text(native,encoding="utf-8")
        env = dict(os.environ)
        for key in ("XDG_CACHE_HOME","XDG_CONFIG_HOME","XDG_DATA_HOME"):
            env[key] = str(root/key)
        env["VAC_WORK_SHIRT_RAW_TRIANGLES"] = str(info["triangles"])
        env["VAC_WORK_SHIRT_RAW_MATERIALS"] = str(info["materials"])
        cmd = [str(Path(exe).resolve()),"--headless","--path",str(project)]
        log = lambda name: args.logs_dir/name if args.logs_dir else None
        run([*cmd,"--editor","--import"],env,log("import.log"))
        run([*cmd,"--script","res://verify.gd"],env,log("instance.log"),"FIELD_FLOWER_TUFT_IMPORT_SMOKE PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glb",type=Path)
    parser.add_argument("--godot",default=os.getenv("GODOT_BIN","godot"))
    parser.add_argument("--logs-dir",type=Path)
    args = parser.parse_args()
    try:
        blob = args.glb.read_bytes()
        info = verify_raw(blob)
        print("FIELD_FLOWER_TUFT_RAW",json.dumps(info, sort_keys=True),flush=True)
        if args.logs_dir:
            args.logs_dir.mkdir(parents=True,exist_ok=True)
        verify_native(blob,info,args)
        return 0
    except (OSError,ValueError,TypeError,AttributeError,KeyError,IndexError,struct.error,subprocess.SubprocessError) as error:
        print(f"QA_FAIL {error}",file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
