#!/usr/bin/env python3
"""Check the Waxy Corn GLB geometry, then cold-import in Godot 4.7.2."""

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


NAME = "WaxyCorn"
MODEL = "waxy_corn.glb"
MIN_SPANS = (.46, 1.15, .46)
MAX_SPANS = (.85, 1.75, .85)
MAX_BYTES = 175_000
CENTRE_TOLERANCE = .035
BUDGET = 1900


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


ROLE_PREFIXES = {
    "MaizeCane": "cane", "MaizeLeaf": "leaf", "MaizeHusk": "husk",
    "WaxyKernel": "ear", "MaizeTassel": "tassel",
}


def material_role(name):
    for prefix, role in ROLE_PREFIXES.items():
        if name.startswith(prefix):
            return role
    raise ValueError(f"unknown waxy-corn swatch {name!r}")


def shell_role(materials):
    values = set(map(material_role, materials))
    require(len(values) == 1, f"ambiguous welded shell materials: {sorted(set(materials))}")
    return next(iter(values))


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
    role = shell_role(materials)
    if role == "cane":
        require(abs(bounds[0][1]) <= 1e-5 and bounds[1][1] > .98, "cane is not a rooted upright stalk")
        require(len([p for p in neighbors if abs(p[1]) <= 1e-5]) >= 5, "cane has no actual rooted foot")
    else:
        require(bounds[0][1] > .001, f"{role} should emerge from the corn, not be grounded independently")
    return {"role":role,"box":bounds,"triangles":len(faces),
            "edges":[(edge,_box(edge)) for edge in directed if edge[0] < edge[1]],
            "faces":[(face,_box(face)) for face in faces]}


def depth_from_front(x,y,face):
    """Project along Godot +Z; return actual interpolated surface Z when hit."""
    a,b,c = face
    ux,uy = b[0]-a[0],b[1]-a[1]
    vx,vy = c[0]-a[0],c[1]-a[1]
    cross = ux*vy-uy*vx
    if abs(cross) < 1e-12:
        return None
    dx,dy = x-a[0],y-a[1]
    u,v = (dx*vy-dy*vx)/cross,(ux*dy-uy*dx)/cross
    if not (u >= -1e-7 and v >= -1e-7 and u+v <= 1+1e-7):
        return None
    return a[2] + u*(b[2]-a[2]) + v*(c[2]-a[2])


def visible_ivory(faces, materials, ear, dominant):
    eligible = [(face, _box(face), label) for face,label in zip(faces,materials)]
    ear_faces = {face for face,_ in ear["faces"]}
    probes = []
    for face, _, label in eligible:
        if face not in ear_faces or label != "WaxyKernelIvory":
            continue
        a,b,c = face
        normal = _cross(_sub(b,a),_sub(c,a))
        if normal[2] <= 1e-9:
            continue
        x,y,z = tuple(sum(v[i] for v in face)/3 for i in range(3))
        # Centroid lies strictly within its projected triangle. Look for
        # any actual occluder rather than treating material or AABB as visibility.
        for other,(low,high),_ in eligible:
            if low[0] <= x <= high[0] and low[1] <= y <= high[1] and high[2] > z + 1e-6:
                hit = depth_from_front(x,y,other)
                if hit is not None and hit > z+1e-6:
                    break
        else:
            probes.append((x,y,z))
    require(len(probes) >= (6 if dominant else 3), f"only {len(probes)} real +Z probes reach exposed ivory")
    low, high = _box(probes)
    require(high[1]-low[1] >= (.10 if dominant else .04) and high[0]-low[0] >= .015,
            "front rays show too little exposed ivory area")
    return {"front_exposed_ivory_rays":len(probes),"visible_ivory_bounds":[low,high]}


def assembly(faces, materials):
    shells = [shell([faces[i] for i in group],[materials[i] for i in group]) for group in groups(faces)]
    classified = defaultdict(list)
    for i,shape in enumerate(shells):
        classified[shape["role"]].append(i)
    counts = {key:len(items) for key,items in classified.items()}
    ear_count = counts.get("ear",0)
    require(counts.get("cane") == 1 and ear_count in (1,2) and counts.get("husk") == 2*ear_count
            and counts.get("leaf") == 6 and counts.get("tassel",0) > 0,
            f"unexpected closed topology: {counts}; need cane, 6 leaves, 1–2 ears with 2 husks each and tassel")
    cane = classified["cane"][0]
    ears = sorted(classified["ear"], key=lambda i:shells[i]["box"][1][1]-shells[i]["box"][0][1],reverse=True)
    for ear in ears:
        low, high = shells[ear]["box"]
        require(low[1] > .46 and high[1] < 1.45 and .09 < high[1]-low[1] < .50,
                "an actual waxy ear must sit at a meaningful mid-cane height")
    contacts = defaultdict(set)
    for i, a in enumerate(shells):
        for j,b in enumerate(shells[i+1:],i+1):
            if _touches(a,b):
                contacts[i].add(j)
                contacts[j].add(i)
    require(all(cane in contacts[i] for i in classified["leaf"]), "a leaf petiole lacks real triangle contact with the stalk")
    ear_husks = {}
    for ear in ears:
        parents = set(classified["husk"]) & contacts[ear]
        require(len(parents) == 2 and all(cane in contacts[i] for i in parents),
                "each ear must cross two distinct husks which actually intersect the cane")
        ear_husks[ear] = parents
    require(len(set().union(*ear_husks.values())) == 2*ear_count, "two ears share a husk or one husk is floating")
    upper = set(classified["tassel"])
    require(all(shells[i]["box"][0][1] >= 1.20 for i in upper), "tassel must be at the upper cane")
    tassel_links = defaultdict(set,{i:links & (upper | {cane}) for i,links in contacts.items() if i in upper | {cane}})
    require(upper <= _reached(cane,tassel_links), "a tassel sprig has no actual cane contact chain")
    require(len(_reached(cane,contacts)) == len(shells), "at least one part is floating without actual linkage")
    return {"shells":counts,
            "ears":[{"bounds":shells[i]["box"],"attached_husks":len(ear_husks[i]),"direct_cane":cane in contacts[i],
                     **visible_ivory(faces,materials,shells[i],k==0)} for k,i in enumerate(ears)],
            "cane_contact_roles":sorted(shells[i]["role"] for i in contacts[cane]),
            "contact_pairs": sum(map(len,contacts.values()))//2}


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
    require(6 <= len(labels) <= 16 and len(set(labels)) == len(labels) and "WaxyKernelIvory" in labels,
            "expected a compact named palette including WaxyKernelIvory")
    require({"cane","leaf","husk","ear"} <= set(map(material_role,labels)), "missing required semantic shades")
    for swatch in swatches:
        pbr = swatch["pbrMetallicRoughness"]
        rgba = pbr["baseColorFactor"]
        if swatch["name"] == "WaxyKernelIvory":
            require(rgba[0] >= rgba[1] >= rgba[2] >= .30 and rgba[0] >= .55,
                    "bright warm ivory ear swatch missing")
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
    with tempfile.TemporaryDirectory(prefix="vac-waxy-corn-") as tmp:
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
        native = native.replace("FARMER_WORK_SHIRT","WAXY_CORN")
        (project / "verify.gd").write_text(native,encoding="utf-8")
        env = dict(os.environ)
        for key in ("XDG_CACHE_HOME","XDG_CONFIG_HOME","XDG_DATA_HOME"):
            env[key] = str(root/key)
        env["VAC_WORK_SHIRT_RAW_TRIANGLES"] = str(info["triangles"])
        env["VAC_WORK_SHIRT_RAW_MATERIALS"] = str(info["materials"])
        cmd = [str(Path(exe).resolve()),"--headless","--path",str(project)]
        log = lambda name: args.logs_dir/name if args.logs_dir else None
        run([*cmd,"--editor","--import"],env,log("import.log"))
        run([*cmd,"--script","res://verify.gd"],env,log("instance.log"),"WAXY_CORN_IMPORT_SMOKE PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glb",type=Path)
    parser.add_argument("--godot",default=os.getenv("GODOT_BIN","godot"))
    parser.add_argument("--logs-dir",type=Path)
    args = parser.parse_args()
    try:
        blob = args.glb.read_bytes()
        info = verify_raw(blob)
        print("WAXY_CORN_RAW",json.dumps(info, sort_keys=True),flush=True)
        if args.logs_dir:
            args.logs_dir.mkdir(parents=True,exist_ok=True)
        verify_native(blob,info,args)
        return 0
    except (OSError,ValueError,TypeError,AttributeError,KeyError,IndexError,struct.error,subprocess.SubprocessError) as error:
        print(f"QA_FAIL {error}",file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
