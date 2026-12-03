#!/usr/bin/env python3
"""Check the Sweet Potato GLB geometry, then cold-import in Godot 4.7.2."""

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
from check_mustard_greens import basal_touches, groups, has_uri, unpack
from check_farmer_work_shirt import (
    NATIVE_CHECK, PROJECT, _cross, _dot, _reached, _sub, _vectors, require, run,
)


NAME = "SweetPotato"
MODEL = "sweet_potato.glb"
FOOTPRINT_MIN, FOOTPRINT_MAX = .55, 1.35
HEIGHT_MIN, HEIGHT_MAX = .15, .65
CENTRE_TOLERANCE = .055
ROOT_HEIGHT = .08
BUDGET = 3000
BYTE_BUDGET = 250 * 1024
VINE_NAMES = {f"SweetVine{k}" for k in "ABCD"}


def material_role(name):
    if name in {"SweetLeaf","SweetLeafShade","SweetLeafSun","SweetLeafBack"}:
        return "blade"
    if name=="SweetRib":
        return "rib"
    if name=="SweetPetiole":
        return "petiole"
    if name in VINE_NAMES | {"SweetVineNode"}:
        return "vine"
    raise ValueError(f"unexpected sweet-potato plant swatch: {name}")


def heart(points,joints,blade_faces=None):
    """Measure taper and the basal notch from projected actual blade vertices."""
    center = tuple(sum(point[i] for point in joints)/len(joints) for i in (0,2))
    length,tip = max((math.dist(center,(p[0],p[2])),p) for p in points)
    require(length >= .08, "heart leaf has insufficient forward reach")
    along = ((tip[0]-center[0])/length,(tip[2]-center[1])/length)
    side = (-along[1],along[0])
    projected = {p:(_dot(_sub((p[0],p[2]),center),along),_dot(_sub((p[0],p[2]),center),side)) for p in points}
    axes = list(projected.values())
    full_width = max(v[1] for v in axes)-min(v[1] for v in axes)
    require(full_width >= .075 and .55 <= length/full_width <= 1.65,
            f"leaf not broad like a heart: reach {length:.6f}, width {full_width:.6f}")
    tip_band = [cross for axial,cross in axes if axial>=.78*length]
    tip_width = max(tip_band)-min(tip_band)
    require(tip_width < .55*full_width,"heart leaf lacks a tapered distal point")
    left = [axial for axial,cross in axes if cross < -.20*full_width]
    right = [axial for axial,cross in axes if cross > .20*full_width]
    middle = [axial for axial,cross in axes if abs(cross)<.08*full_width]
    require(left and right and middle, "heart leaf lacks paired basal lobes and central notch")
    notch_depth = min(middle)-max(min(left),min(right))
    require(notch_depth >= .006, f"no measurable central heart notch behind broad basal lobes: {notch_depth:.6f}")
    silhouette_notch = None
    if blade_faces is not None:
        def rear_at(cross_line):
            hits = []
            for face in blade_faces:
                for p,q in zip(face,face[1:]+face[:1]):
                    ax0,c0 = projected[p]
                    ax1,c1 = projected[q]
                    if abs(c0-cross_line) <= 1e-10:
                        hits.append(ax0)
                    if min(c0,c1) < cross_line < max(c0,c1):
                        hits.append(ax0+(ax1-ax0)*(cross_line-c0)/(c1-c0))
            require(hits, "heart notch sample missed a blade zone")
            return min(hits)
        silhouette_notch = rear_at(0)-max(rear_at(-.36*full_width),rear_at(.36*full_width))
        require(silhouette_notch>=.006,
                f"triangle silhouette fills the projected heart notch: {silhouette_notch:.6f}")
    return {"blade_reach":round(length,6),"blade_width":round(full_width,6),"tip_width":round(tip_width,6),
            "planar_basal_notch_depth":round(notch_depth,6),
            "triangle_silhouette_notch":round(silhouette_notch,6) if silhouette_notch is not None else None,
            "tip_xyz":tip}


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
    edges = [edge for edge in directed if edge[0] < edge[1]]
    info = {"box":bounds, "triangles":len(faces),"faces":[(f,_box(f)) for f in faces],
            "edges":[(edge,_box(edge)) for edge in edges]}
    if set(roles) == {"vine"}:
        names = set(materials)
        identity = names - {"SweetVineNode"}
        require(len(identity)==1 and "SweetVineNode" in names, "expected a single identifiable vine with visible nodes")
        roots = [p for p in neighbors if abs(p[1]) <= 1e-5]
        require(abs(bounds[0][1]) <= 1e-5 and len(roots) >= 4,
                "each aquatic vine must have a real grounded foot")
        root_diameter = max(math.dist(a,b) for a in roots for b in roots)
        require(.005 < root_diameter <= .070, "vine footprint is not slender")
        extent = _sub(bounds[1],bounds[0])
        require(max(extent[0],extent[2]) >= .16, "vine did not visibly trail from its base")
        require(extent[1] < .22, "vine should stay low, not resemble a trunk")
        info.update({"role":"vine","id":next(iter(identity)),"root_diameter":round(root_diameter,6),
            "root_edges":[(e,_box(e)) for e in edges if min(v[1] for v in e)<ROOT_HEIGHT],
            "root_faces":[(f,_box(f)) for f in faces if min(v[1] for v in f)<ROOT_HEIGHT]})
        return info
    require(set(roles) == {"blade","rib","petiole"}, "a full leaf requires blade, rib and petiole in one watertight shell")
    points = {role: {p for f,label in zip(faces,roles) if label==role for p in f} for role in ("blade","rib","petiole")}
    leaves = points["blade"] | points["rib"]
    junction = points["petiole"] & leaves
    require(len(junction) >= 3 and len(points["blade"] & points["rib"]) >= 4,
            "no welded blade/rib/petiole junction in leaf shell")
    stem_bounds, blade_bounds = _box(points["petiole"]), _box(leaves)
    require(stem_bounds[0][1] < blade_bounds[0][1] - .018,
            "narrow petiole does not run down to a lower attachment")
    blade_faces = [face for face,role in zip(faces,roles) if role in {"blade","rib"}]
    info.update({"role":"leaf","morphology":heart(leaves,junction,blade_faces),
                 "petiole_bounds":stem_bounds,
                 "petiole":{"faces":[(f,_box(f)) for f,l in zip(faces,roles) if l=="petiole"],
                            "edges":[(e,_box(e)) for e in edges if all(p in points["petiole"] for p in e)],
                            "box":stem_bounds}})
    return info


def assembly(faces,materials):
    shells = [shell([faces[i] for i in group],[materials[i] for i in group]) for group in groups(faces)]
    vines = [shape for shape in shells if shape["role"]=="vine"]
    leaves = [shape for shape in shells if shape["role"]=="leaf"]
    require(len(vines)==4 and {part["id"] for part in vines}==VINE_NAMES and len(leaves)==12,
            f"expected four rooted vines and twelve continuous leaves, got {len(vines)} and {len(leaves)}")
    basal = defaultdict(set)
    for i,vine in enumerate(vines):
        for j,other in enumerate(vines[i+1:],i+1):
            if basal_touches(vine,other):
                basal[i].add(j)
                basal[j].add(i)
    require(len(_reached(0,basal))==4, "four vine roots lack true common surface connectivity")

    linked = Counter()
    report = []
    for i,leaf in enumerate(leaves):
        attached = [vine["id"] for vine in vines if _touches(leaf["petiole"],vine)]
        require(len(attached)==1,
                f"leaf {i+1}: petiole must actually cross one vine surface, got {attached}")
        linked[attached[0]] += 1
        report.append({"vine":attached[0],**leaf["morphology"]})
    require(all(linked[vine["id"]]==3 for vine in vines), "each vine must carry three genuine leaves")
    return {"shell_counts":{"vine":4,"leaf":12},"basal_contact_pairs":sum(map(len,basal.values()))//2,
            "links_by_vine":dict(linked),"root_diameters":{v["id"]:v["root_diameter"] for v in vines},"leaves":report}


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
    require(4 <= len(labels) <= 14 and len(set(labels)) == len(labels), "expected a compact named matte palette")
    require({material_role(label) for label in labels} == {"vine","blade","rib","petiole"}, "missing sweet-potato plant material group")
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
    require(abs(low[1]) <= 1e-5 and FOOTPRINT_MIN <= max(spans[0],spans[2]) <= FOOTPRINT_MAX
            and HEIGHT_MIN <= spans[1] <= HEIGHT_MAX, f"ground Y=0 or footprint/height outside envelope: {low} .. {high}")
    require(max(spans[0],spans[2]) >= 1.45*spans[1], "crop must spread low across the field")
    require(all(abs((low[i]+high[i])/2) <= CENTRE_TOLERANCE for i in (0,2)), "horizontal envelope is off-center")
    return {"sha256":hashlib.sha256(blob).hexdigest(),"bytes":len(blob),"low":low,"high":high,"spans":spans,
            "triangles":len(faces),"materials":len(swatches), **assembly(faces,materials)}


def verify_native(blob, info, args):
    exe = shutil.which(os.path.expanduser(args.godot))
    require(exe is not None, "Godot 4.7.2 missing; specify --godot")
    with tempfile.TemporaryDirectory(prefix="vac-sweet-potato-") as tmp:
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
        native = native.replace("FARMER_WORK_SHIRT","SWEET_POTATO")
        (project / "verify.gd").write_text(native,encoding="utf-8")
        env = dict(os.environ)
        for key in ("XDG_CACHE_HOME","XDG_CONFIG_HOME","XDG_DATA_HOME"):
            env[key] = str(root/key)
        env["VAC_WORK_SHIRT_RAW_TRIANGLES"] = str(info["triangles"])
        env["VAC_WORK_SHIRT_RAW_MATERIALS"] = str(info["materials"])
        cmd = [str(Path(exe).resolve()),"--headless","--path",str(project)]
        log = lambda name: args.logs_dir/name if args.logs_dir else None
        run([*cmd,"--editor","--import"],env,log("import.log"))
        run([*cmd,"--script","res://verify.gd"],env,log("instance.log"),"SWEET_POTATO_IMPORT_SMOKE PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glb",type=Path)
    parser.add_argument("--godot",default=os.getenv("GODOT_BIN","godot"))
    parser.add_argument("--logs-dir",type=Path)
    args = parser.parse_args()
    try:
        blob = args.glb.read_bytes()
        info = verify_raw(blob)
        print("SWEET_POTATO_RAW",json.dumps(info, sort_keys=True),flush=True)
        if args.logs_dir:
            args.logs_dir.mkdir(parents=True,exist_ok=True)
        verify_native(blob,info,args)
        return 0
    except (OSError,ValueError,TypeError,AttributeError,KeyError,IndexError,struct.error,subprocess.SubprocessError) as error:
        print(f"QA_FAIL {error}",file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
