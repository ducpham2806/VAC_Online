#!/usr/bin/env python3
"""Check the Scallion GLB geometry, then cold-import in Godot 4.7.2."""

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
from check_mustard_greens import groups, has_uri, unpack
from check_waxy_corn import depth_from_front
from check_farmer_work_shirt import (
    NATIVE_CHECK, PROJECT, _cross, _dot, _reached, _sub, _vectors, require, run,
)


NAME = "Scallion"
MODEL = "scallion.glb"
CENTRE_TOLERANCE = .035
BUDGET = 2200
WHITE = frozenset(("SheathIvory", "SheathWarm"))


def material_role(name):
    if name in WHITE or name=="SheathTransition":
        return "sheath"
    if name in {"ScallionGreen","ScallionGreenLight","ScallionGreenDeep"}:
        return "leaf"
    raise ValueError(f"unexpected scallion swatch: {name}")


def section_widths(faces, y):
    points = set()
    for f in faces:
        for a,b in zip(f,f[1:]+f[:1]):
            if min(a[1],b[1]) < y < max(a[1],b[1]):
                t = (y-a[1])/(b[1]-a[1])
                points.add((a[0]+(b[0]-a[0])*t,a[2]+(b[2]-a[2])*t))
    require(len(points)>=4, f"profile has no meaningful closed section at {y:.6f}")
    widths = []
    for k in range(24):
        heading = math.pi*k/24
        projection = [_dot(v,(math.cos(heading),math.sin(heading))) for v in points]
        widths.append(max(projection)-min(projection))
    return min(widths),max(widths)


def measurable_white(shells, faces, materials):
    """Actual unoccluded white surfaces from fixed orthographic yaw samples."""
    for degrees in (0,30,-30,60,-60,90,-90,120,-120,150,-150,180):
        a = math.radians(degrees)
        sine,cosine = math.sin(a),math.cos(a)
        def rotated(p):
            x,y,z = p
            return (x*cosine-z*sine,y,x*sine+z*cosine)
        transformed = [tuple(map(rotated,f)) for f in faces]
        indexed = [(f,_box(f)) for f in transformed]
        details = []
        for sheath in shells:
            samples = []
            for index in sheath["indices"]:
                if materials[index] not in WHITE:
                    continue
                f = transformed[index]
                p,q,r = f
                if _cross(_sub(q,p),_sub(r,p))[2] <= 1e-9:
                    continue
                x,y,z = tuple(sum(vertex[i] for vertex in f)/3 for i in range(3))
                for other,(low,high) in indexed:
                    if low[0]<=x<=high[0] and low[1]<=y<=high[1] and high[2]>z+1e-6:
                        hit = depth_from_front(x,y,other)
                        if hit is not None and hit>z+1e-6:
                            break
                else:
                    samples.append((x,y,z))
            if len(samples)<5:
                break
            low,high = _box(samples)
            if high[1]-low[1]<.025 or high[0]-low[0]<.006:
                break
            details.append({"unoccluded_rays":len(samples),"white_y":[round(low[1],6),round(high[1],6)],
                            "white_screen_width":round(high[0]-low[0],6)})
        if len(details)==len(shells):
            return {"yaw_deg":degrees,"sheaths":details}
    raise ValueError("no sampled view shows every rooted pale sheath without occlusion")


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
    names = set(materials)
    roles = set(map(material_role,names))
    require(len(roles)==1, "expected independent single-role sheath and leaf shells")
    role = next(iter(roles))
    low,high = bounds[0][1],bounds[1][1]
    height = high-low
    profiles = [section_widths(faces,low+height*f) for f in (.143,.289,.477,.623,.783)]
    max_width = max(hi for _,hi in profiles)
    min_roundness = min(lo/hi for lo,hi in profiles)
    require(min_roundness>=.48, f"{role} section is too flat for a tubular profile: {min_roundness:.5f}")
    if role=="sheath":
        require(abs(low)<=1e-5 and height>=.065 and height/max_width>=1.55,
                "separate sheath lacks a ground-rooted long narrow stalk")
        require(max_width <= .070 and max(hi for _,hi in profiles[:2]) <= 1.55*min(hi for _,hi in profiles[2:4]),
                "basal profile swells like an onion bulb instead of a narrow sheath")
        require(bool(names & WHITE) and "SheathTransition" in names,"sheath needs actual pale surface and green transition")
    else:
        require(low > .035 and height>=.105 and height/max_width>=4.0 and max_width<=.045,
                "green leaf must be thin and upright, not a broad blade")
    return {"role":role,"box":bounds,"triangles":len(faces),"faces":[(face,_box(face)) for face in faces],
            "edges":[(e,_box(e)) for e in directed if e[0]<e[1]],
            "height":round(height,6),"max_profile_width":round(max_width,6),"min_profile_roundness":round(min_roundness,6)}


def assembly(faces,materials):
    shapes = []
    for group in groups(faces):
        checked = shell([faces[i] for i in group],[materials[i] for i in group])
        shapes.append({**checked,"indices":group})
    sheaths = [shape for shape in shapes if shape["role"]=="sheath"]
    leaves = [shape for shape in shapes if shape["role"]=="leaf"]
    require(4<=len(sheaths)<=6 and len(leaves)==3*len(sheaths),
            f"expected 4–6 pale sheaths with 3 green tubes each, got {len(sheaths)} + {len(leaves)}")
    footprints = [tuple((part["box"][0][i]+part["box"][1][i])/2 for i in (0,2)) for part in sheaths]
    require(all(math.dist(a,b)>=.015 for i,a in enumerate(footprints) for b in footprints[i+1:]),
            "sheaths are not spatially distinguishable")
    linked = Counter()
    for i,leaf in enumerate(leaves):
        parents = [j for j,sheath in enumerate(sheaths) if _touches(leaf,sheath)]
        require(len(parents)==1, f"green tube {i+1}: expected actual surface contact with one rooted sheath, got {parents}")
        linked[parents[0]] += 1
    require(all(linked[j]==3 for j in range(len(sheaths))), "not all rooted sheaths carry their three leaf tubes")
    def spans(shapes,key):
        nums = [shape[key] for shape in shapes]
        return [min(nums),max(nums)]
    return {"shell_counts":{"sheath":len(sheaths),"leaf":len(leaves)},
            "attached_leaf_tubes_by_sheath":list(linked[j] for j in range(len(sheaths))),
            "geometry":{"sheath_widths":spans(sheaths,"max_profile_width"),"leaf_widths":spans(leaves,"max_profile_width"),
                        "leaf_upright_heights":spans(leaves,"height"),"leaf_min_roundness":spans(leaves,"min_profile_roundness")},
            "white_visibility":measurable_white(sheaths,faces,materials)}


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
    require(set(labels) == WHITE | {"SheathTransition","ScallionGreen","ScallionGreenLight","ScallionGreenDeep"}
            and len(labels)==6, "expected six named pale and green matte swatches")
    for swatch in swatches:
        pbr = swatch["pbrMetallicRoughness"]
        rgba = pbr["baseColorFactor"]
        if swatch["name"] in WHITE:
            require(min(rgba[:3]) >= .32 and max(rgba[:3]) >= .55 and max(rgba[:3])-min(rgba[:3]) <= .43,
                    "pale sheath swatch is not actually light off-white")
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
    require(abs(low[1]) <= 1e-5 and all(v>0 for v in spans), f"must be grounded Y=0 and nonempty: {low} .. {high}")
    require(all(abs((low[i]+high[i])/2) <= CENTRE_TOLERANCE for i in (0,2)), "horizontal envelope is off-center")
    return {"sha256":hashlib.sha256(blob).hexdigest(),"bytes":len(blob),"low":low,"high":high,"spans":spans,
            "triangles":len(faces),"materials":len(swatches), **assembly(faces,materials)}


def verify_native(blob, info, args):
    exe = shutil.which(os.path.expanduser(args.godot))
    require(exe is not None, "Godot 4.7.2 missing; specify --godot")
    with tempfile.TemporaryDirectory(prefix="vac-scallion-") as tmp:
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
        native = native.replace("FARMER_WORK_SHIRT","SCALLION")
        (project / "verify.gd").write_text(native,encoding="utf-8")
        env = dict(os.environ)
        for key in ("XDG_CACHE_HOME","XDG_CONFIG_HOME","XDG_DATA_HOME"):
            env[key] = str(root/key)
        env["VAC_WORK_SHIRT_RAW_TRIANGLES"] = str(info["triangles"])
        env["VAC_WORK_SHIRT_RAW_MATERIALS"] = str(info["materials"])
        cmd = [str(Path(exe).resolve()),"--headless","--path",str(project)]
        log = lambda name: args.logs_dir/name if args.logs_dir else None
        run([*cmd,"--editor","--import"],env,log("import.log"))
        run([*cmd,"--script","res://verify.gd"],env,log("instance.log"),"SCALLION_IMPORT_SMOKE PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glb",type=Path)
    parser.add_argument("--godot",default=os.getenv("GODOT_BIN","godot"))
    parser.add_argument("--logs-dir",type=Path)
    args = parser.parse_args()
    try:
        blob = args.glb.read_bytes()
        info = verify_raw(blob)
        print("SCALLION_RAW",json.dumps(info, sort_keys=True),flush=True)
        if args.logs_dir:
            args.logs_dir.mkdir(parents=True,exist_ok=True)
        verify_native(blob,info,args)
        return 0
    except (OSError,ValueError,TypeError,AttributeError,KeyError,IndexError,struct.error,subprocess.SubprocessError) as error:
        print(f"QA_FAIL {error}",file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
