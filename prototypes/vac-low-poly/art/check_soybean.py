#!/usr/bin/env python3
"""Check the Soybean GLB geometry, then cold-import in Godot 4.7.2."""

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
from check_waxy_corn import depth_from_front, groups, has_uri, unpack
from check_farmer_work_shirt import (
    NATIVE_CHECK, PROJECT, _cross, _dot, _reached, _sub, _vectors, require, run,
)


NAME = "Soybean"
MODEL = "soybean.glb"
SIZE_LIMIT = (.92,.92,.92)
CENTRE_TOLERANCE = .045
BUDGET = 3000
BYTE_BUDGET = 250*1024


def material_role(name):
    if name in {"SoyStem","SoyStemLight"}:
        return "stem"
    if name == "SoyPetiole":
        return "petiole"
    if name.startswith("SoyLeaf") or name=="SoyRib":
        return "leaflet"
    if name == "SoyPodStalk":
        return "peduncle"
    if name.startswith("SoyPod"):
        return "pod"
    raise ValueError(f"unexpected soybean swatch: {name}")


def body_profile(faces, vertices):
    """Find real geometric pod swellings separated by a narrower neck."""
    a,b = max(((a,b) for a in vertices for b in vertices if a < b),key=lambda ab:math.dist(*ab))
    length = math.dist(a,b)
    require(length >= .045, "pod too short to distinguish as an attached shell")
    direction = tuple(x/length for x in _sub(b,a))
    positions = {p:_dot(_sub(p,a),direction)/length for p in vertices}
    profile = []
    for i in range(5,56):
        at = i/60
        transverse = []
        for face in faces:
            for p,q in zip(face,face[1:]+face[:1]):
                u,v = positions[p],positions[q]
                if min(u,v)<at<max(u,v):
                    scale = (at-u)/(v-u)
                    transverse.append(tuple(x+scale*(y-x) for x,y in zip(p,q)))
        require(len(transverse)>=3, "pod has discontinuous longitudinal profile")
        profile.append(max(math.dist(x,y) for x in transverse for y in transverse))
    width = max(profile)
    require(.012 <= width <= .060 and length/width >= 2.,
            f"pod is not an elongated rounded seed-shell ({length:.6f}/{width:.6f})")
    lobes = [i for i in range(2,len(profile)-2)
             if max(profile[i-2:i]) < profile[i] >= max(profile[i+1:i+3])]
    separations = [(a,b,min(profile[a:b+1])/min(profile[a],profile[b])) for a in lobes for b in lobes
                   if b-a>=5]
    require(any(ratio<.98 for _,_,ratio in separations), "pod lacks two true swellings separated by a narrower waist")
    return {"length":round(length,6),"width":round(width,6),
            "waist_ratio":round(min(ratio for _,_,ratio in separations),6)}


def visible_groups(faces, pod_indices, groups_of_pods):
    """Straight orthographic rays sample separate front pods in both hubs."""
    for angle in (0, 25, -25, 50, -50, 75, -75):
        sine,cosine = math.sin(math.radians(angle)),math.cos(math.radians(angle))
        projected = [tuple((x*cosine-z*sine,y,x*sine+z*cosine) for x,y,z in f) for f in faces]
        indexed = [(f,_box(f)) for f in projected]
        hits = {}
        for pod,index_set in pod_indices.items():
            num = 0
            for i in index_set:
                f = projected[i]
                p,q,r = f
                if _cross(_sub(q,p),_sub(r,p))[2] <= 1e-9:
                    continue
                x,y,z = tuple(sum(v[i] for v in f)/3 for i in range(3))
                for other,(low,high) in indexed:
                    if low[0]<=x<=high[0] and low[1]<=y<=high[1] and high[2]>z+1e-6:
                        hit = depth_from_front(x,y,other)
                        if hit is not None and hit>z+1e-6:
                            break
                else:
                    num += 1
            hits[pod] = num
        if all(sum(hits[pod]>=4 for pod in group)>=2 for group in groups_of_pods.values()):
            return {"orthographic_yaw":angle,"visible_samples_by_pod":[[hits[i] for i in ids] for ids in groups_of_pods.values()]}
    raise ValueError("no orthographic yaw exposed at least two spatially distinct pods per front cluster")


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
    roles = [material_role(name) for name in materials]
    distinct = set(roles)
    require(len(distinct)==1 or distinct=={"leaflet","petiole"},
            f"unexpected combined roles in a standalone shell: {sorted(distinct)}")
    part = "leaflet" if "leaflet" in distinct else next(iter(distinct))
    edges = [e for e in directed if e[0]<e[1]]
    info = {"role":part,"box":bounds,"triangles":len(faces),"faces":[(f,_box(f)) for f in faces],
            "edges":[(e,_box(e)) for e in edges]}
    if part=="stem":
        require(abs(bounds[0][1])<=1e-5 and len([p for p in neighbors if abs(p[1])<=1e-5])>=4,
                "the central stem must have a real grounded foot")
        require(bounds[1][1]>=.25,"central stem too short")
    else:
        require(bounds[0][1]>.03, f"{part} unexpectedly reaches ground, separate from its parent")
    if part=="leaflet":
        petiole_faces = [f for f,role in zip(faces,roles) if role=="petiole"]
        petiole_points = {p for f in petiole_faces for p in f}
        blade_points = {p for f,role in zip(faces,roles) if role=="leaflet" for p in f}
        joint = petiole_points & blade_points
        require(petiole_faces and len(joint)>=3 and "SoyRib" in materials,
                "leaflet needs a real welded short petiole and rib")
        base = tuple(sum(p[i] for p in joint)/len(joint) for i in range(3))
        max_reach,tip = max((math.dist(base,p),p) for p in blade_points)
        require(max_reach >= .040,"trifoliate leaflet is just a stub")
        shape = {"faces":[(f,_box(f)) for f in petiole_faces],
                 "edges":[(e,_box(e)) for e in edges if all(p in petiole_points for p in e)],
                 "box":_box(petiole_points)}
        info.update({"attachment":shape,"tip":tip})
    if part=="pod":
        require("SoyPodTan" in materials, "pod lacks its actual warm-toned surface")
        info["pod_profile"] = body_profile(faces,set(neighbors))
    return info


def assembly(faces,materials):
    shapes = []
    for group in groups(faces):
        shape = shell([faces[i] for i in group],[materials[i] for i in group])
        shapes.append({**shape,"indices":group})
    slots = {label:[i for i,s in enumerate(shapes) if s["role"]==label]
             for label in ("stem","petiole","leaflet","peduncle","pod")}
    counts = {label:len(i) for label,i in slots.items()}
    require(counts == {"stem":1,"petiole":4,"leaflet":12,"peduncle":2,"pod":6},
            f"expected rooted stem, 4 trifoliate branches and 2 pod clusters: {counts}")
    stem = shapes[slots["stem"][0]]
    for part in ("petiole","peduncle"):
        for i in slots[part]:
            require(_touches(shapes[i],stem), f"{part} {i} lacks actual stem triangle contact")

    ownership = {}
    for leaf,parent in (("leaflet","petiole"),("pod","peduncle")):
        attached = defaultdict(list)
        for i in slots[leaf]:
            geometry = shapes[i].get("attachment",shapes[i])
            candidates = [j for j in slots[parent] if _touches(shapes[j],geometry)]
            require(len(candidates)==1, f"{leaf} {i} must actually contact one {parent}, got {candidates}")
            attached[candidates[0]].append(i)
        require(all(len(attached[p])==3 for p in slots[parent]), f"each {parent} must carry three separate {leaf} shells")
        ownership[leaf] = attached
    for ids in ownership["leaflet"].values():
        require(all(math.dist(shapes[i]["tip"],shapes[j]["tip"])>=.040 for i in ids for j in ids if i<j),
                "three physical leaflets must extend into distinct tips")
    return {"shell_counts":counts,"trifoliate_sizes":[len(i) for i in ownership["leaflet"].values()],
            "pod_cluster_sizes":[len(i) for i in ownership["pod"].values()],
            "pod_geometry":[shapes[i]["pod_profile"] for i in slots["pod"]],
            "pod_visibility":visible_groups(faces,{i:shapes[i]["indices"] for i in slots["pod"]},ownership["pod"])}


def verify_raw(blob):
    require(len(blob)<=BYTE_BUDGET, "GLB exceeds 250 KiB")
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
    require(5 <= len(labels) <= 18 and len(set(labels)) == len(labels), "expected a compact named matte palette")
    require({material_role(label) for label in labels} == {"stem","petiole","leaflet","peduncle","pod"}, "missing soybean plant category")
    for swatch in swatches:
        pbr = swatch["pbrMetallicRoughness"]
        rgba = pbr["baseColorFactor"]
        if swatch["name"] == "SoyPodTan":
            require(.16 <= rgba[0] and rgba[0] >= rgba[1] >= rgba[2] and rgba[0]-rgba[2] >= .065,
                    "mature seed pod is not actually warm straw/tan")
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
    require(abs(low[1]) <= 1e-5 and all(0<s<=limit for s,limit in zip(spans,SIZE_LIMIT)),
            f"ground Y=0 or compact span outside envelope: {low} .. {high}")
    require(all(abs((low[i]+high[i])/2) <= CENTRE_TOLERANCE for i in (0,2)), "horizontal envelope is off-center")
    return {"sha256":hashlib.sha256(blob).hexdigest(),"bytes":len(blob),"low":low,"high":high,"spans":spans,
            "triangles":len(faces),"materials":len(swatches), **assembly(faces,materials)}


def verify_native(blob, info, args):
    exe = shutil.which(os.path.expanduser(args.godot))
    require(exe is not None, "Godot 4.7.2 missing; specify --godot")
    with tempfile.TemporaryDirectory(prefix="vac-soybean-") as tmp:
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
        native = native.replace("FARMER_WORK_SHIRT","SOYBEAN")
        (project / "verify.gd").write_text(native,encoding="utf-8")
        env = dict(os.environ)
        for key in ("XDG_CACHE_HOME","XDG_CONFIG_HOME","XDG_DATA_HOME"):
            env[key] = str(root/key)
        env["VAC_WORK_SHIRT_RAW_TRIANGLES"] = str(info["triangles"])
        env["VAC_WORK_SHIRT_RAW_MATERIALS"] = str(info["materials"])
        cmd = [str(Path(exe).resolve()),"--headless","--path",str(project)]
        log = lambda name: args.logs_dir/name if args.logs_dir else None
        run([*cmd,"--editor","--import"],env,log("import.log"))
        run([*cmd,"--script","res://verify.gd"],env,log("instance.log"),"SOYBEAN_IMPORT_SMOKE PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glb",type=Path)
    parser.add_argument("--godot",default=os.getenv("GODOT_BIN","godot"))
    parser.add_argument("--logs-dir",type=Path)
    args = parser.parse_args()
    try:
        blob = args.glb.read_bytes()
        info = verify_raw(blob)
        print("SOYBEAN_RAW",json.dumps(info, sort_keys=True),flush=True)
        if args.logs_dir:
            args.logs_dir.mkdir(parents=True,exist_ok=True)
        verify_native(blob,info,args)
        return 0
    except (OSError,ValueError,TypeError,AttributeError,KeyError,IndexError,struct.error,subprocess.SubprocessError) as error:
        print(f"QA_FAIL {error}",file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
