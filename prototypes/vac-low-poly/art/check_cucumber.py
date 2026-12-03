#!/usr/bin/env python3
"""Check the Cucumber GLB geometry, then cold-import in Godot 4.7.2."""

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


NAME = "Cucumber"
MODEL = "cucumber.glb"
SIZE_LIMIT = (1.31,1.10,.80)
CENTRE_TOLERANCE = .045
BUDGET = 3000
BYTE_BUDGET = 250*1024


def material_role(name):
    if name.startswith("TrellisBamboo"):
        return "bamboo"
    if name.startswith("CucumberVine"):
        return "vine"
    if name == "CucumberPeduncle":
        return "peduncle"
    if name.startswith("CucumberLeaf") or name=="CucumberRib":
        return "leaf"
    if name.startswith("CucumberFruit"):
        return "fruit"
    raise ValueError(f"unexpected cucumber swatch: {name}")


def stripe_regions(stripe_faces):
    by_edge = defaultdict(set)
    use_edges = []
    for i,f in enumerate(stripe_faces):
        edges = tuple(tuple(sorted(e)) for e in zip(f,f[1:]+f[:1]))
        use_edges.append(edges)
        for edge in edges:
            by_edge[edge].add(i)
    remaining = set(range(len(stripe_faces)))
    while remaining:
        pend, chunk = [min(remaining)], []
        remaining.remove(pend[0])
        while pend:
            i = pend.pop()
            chunk.append(stripe_faces[i])
            for edge in use_edges[i]:
                found = by_edge[edge] & remaining
                pend.extend(found)
                remaining -= found
        yield chunk


def fruit_profile(faces,materials):
    points = {p for f in faces for p in f}
    a,b = max(((a,b) for a in points for b in points if a < b),key=lambda ab:math.dist(*ab))
    length = math.dist(a,b)
    require(.10 <= length <= .50, "fruit is not a substantially elongated cucumber")
    direction = tuple(v/length for v in _sub(b,a))
    position = {p:_dot(_sub(p,a),direction)/length for p in points}
    widths=[]
    for at in (.25,.40,.55,.70,.80):
        section = []
        for f in faces:
            for p,q in zip(f,f[1:]+f[:1]):
                u,v=position[p],position[q]
                if min(u,v) < at < max(u,v):
                    t=(at-u)/(v-u)
                    section.append(tuple(x+(y-x)*t for x,y in zip(p,q)))
        require(len(section)>=4,"fruit profile is discontinuous")
        widths.append(max(math.dist(x,y) for x in section for y in section))
    width=max(widths)
    require(.020<=width<=.12 and length/width>=2.2,
            f"fruit outline should be an elongated tube not a sphere: {length:.6f}/{width:.6f}")
    stripe = [f for f,m in zip(faces,materials) if m=="CucumberFruitStripe"]
    runs=[]
    for region in stripe_regions(stripe):
        along=[position[p] for f in region for p in f]
        run=max(along)-min(along)
        if run>=.52:
            runs.append(round(run,6))
    require(runs, "fruit lacks an actual continuous longitudinal stripe covering at least 52% of its axis")
    return {"length":round(length,6),"cross_section_width":round(width,6),"stripe_axial_fractions":sorted(runs)}


def visible_stripes(faces,materials,fruit_indices):
    """Actual open pale-green surface samples from near front, not identity by name."""
    for angle in (0, 25, -25, 50, -50):
        sine,cosine = math.sin(math.radians(angle)),math.cos(math.radians(angle))
        projected = [tuple((x*cosine-z*sine,y,x*sine+z*cosine) for x,y,z in f) for f in faces]
        indexed = [(f,_box(f)) for f in projected]
        details=[]
        for indices in fruit_indices:
            samples=[]
            for i in indices:
                if materials[i]!="CucumberFruitStripe": continue
                f=projected[i]
                p,q,r=f
                if _cross(_sub(q,p),_sub(r,p))[2]<=1e-9: continue
                x,y,z=tuple(sum(v[k] for v in f)/3 for k in range(3))
                for other,(low,high) in indexed:
                    if low[0]<=x<=high[0] and low[1]<=y<=high[1] and high[2]>z+1e-6:
                        hit=depth_from_front(x,y,other)
                        if hit is not None and hit>z+1e-6:
                            break
                else:
                    samples.append((x,y,z))
            if len(samples)<4: break
            ymin,ymax=min(v[1] for v in samples),max(v[1] for v in samples)
            if ymax-ymin<.035: break
            details.append({"unoccluded_stripe_rays":len(samples),"visible_vertical_span":round(ymax-ymin,6)})
        if len(details)==len(fruit_indices):
            return {"orthographic_yaw":angle,"stripes":details}
    raise ValueError("no front angular sample visibly exposes the stripes on both hanging fruit")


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
    roles = list(map(material_role,materials))
    role_set = set(roles)
    require(len(role_set)==1 or role_set=={"leaf","vine"},f"unexpected merged roles in one shell: {sorted(role_set)}")
    kind="leaf" if "leaf" in role_set else next(iter(role_set))
    size=_sub(bounds[1],bounds[0])
    edges=[e for e in directed if e[0]<e[1]]
    info={"role":kind,"box":bounds,"triangles":len(faces),"faces":[(f,_box(f)) for f in faces],
          "edges":[(e,_box(e)) for e in edges]}
    if kind=="bamboo":
        if size[1]>=3*max(size[0],size[2]):
            require(abs(bounds[0][1])<=1e-5,"bamboo stake not individually grounded")
            require(len([p for p in neighbors if abs(p[1])<=1e-5])>=4,"bamboo stake lacks a real foot")
            info["role"]="stake"
        else:
            require(size[0]>=3.5*max(size[1],size[2]) and bounds[0][1]>.03,"bamboo rail must face X, low and above ground")
            info["role"]="rail"
    elif kind=="fruit":
        require(bounds[0][1]>.045 and size[1]>=.10, "fruit needs to hang visibly clear of ground")
        require({"CucumberFruit","CucumberFruitStripe"}<=set(materials),"fruit lacks distinct base green and pale stripe surfaces")
        info["shape"]=fruit_profile(faces,materials)
    elif kind=="leaf":
        require(size[0]+size[2]>=.10 and bounds[0][1]>.035,"leaf shell lacks real lamina")
        base = [f for f,label in zip(faces,roles) if label=="vine"]
        base_points = {p for f in base for p in f}
        leaf_points = {p for f,label in zip(faces,roles) if label=="leaf" for p in f}
        require(len(base_points & leaf_points)>=3,"leaf has no welded actual petiole")
        info["attachment"]={"faces":[(f,_box(f)) for f in base],"box":_box(base_points),
                            "edges":[(e,_box(e)) for e in edges if all(p in base_points for p in e)]}
    elif kind=="peduncle":
        require(bounds[0][1]>.05,"peduncle must hang from the vine")
    return info


def assembly(faces,materials):
    shapes=[]
    for group in groups(faces):
        proof=shell([faces[i] for i in group],[materials[i] for i in group])
        shapes.append({**proof,"indices":group})
    slots={k:[i for i,s in enumerate(shapes) if s["role"]==k] for k in ("stake","rail","vine","leaf","peduncle","fruit")}
    counts={k:len(v) for k,v in slots.items()}
    require(counts=={"stake":3,"rail":3,"vine":2,"leaf":7,"peduncle":2,"fruit":2},
            f"need 3 grounded stakes, 3 rails, 2 vines, 7 leaves and 2 stemmed fruit; got {counts}")
    contacts=defaultdict(set)
    for i,a in enumerate(shapes):
        for j,b in enumerate(shapes[i+1:],i+1):
            if _touches(a,b):
                contacts[i].add(j)
                contacts[j].add(i)
    stakes, rails, vines=(set(slots[key]) for key in ("stake","rail","vine"))
    require(all(len(contacts[i]&stakes)>=2 for i in rails) and all(contacts[i]&rails for i in stakes),
            "bamboo trellis members do not form actual cross joints")
    floor=[i for i in vines if abs(shapes[i]["box"][0][1])<=1e-5]
    require(floor and all(contacts[i] & (vines-{i}) for i in vines),"rooted vine pair has no true joined stem contact")
    require(any(contacts[i] & (stakes|rails) for i in vines),"vine does not physically contact the bamboo trellis")
    require(all(any(_touches(shapes[i]["attachment"],shapes[v]) for v in vines) for i in slots["leaf"]),
            "a leaf petiole has no actual vine triangle crossing")
    require(all(contacts[i]&vines for i in slots["peduncle"]), "fruit peduncle does not actually contact vine")
    stems=set(slots["peduncle"])
    linked={}
    for fruit in slots["fruit"]:
        parent=contacts[fruit]&stems
        require(len(parent)==1, f"fruit {fruit} must actually intersect exactly one peduncle, got {sorted(parent)}")
        linked[fruit]=next(iter(parent))
    require(set(linked.values())==stems,"fruits share a stalk or one designated peduncle is unused")
    require(len(_reached(floor[0],contacts))==len(shapes),"disconnected plant/trellis shell")
    return {"shell_counts":counts,"grounded_vines":len(floor),
            "rail_to_stake_contacts":[len(contacts[i]&stakes) for i in slots["rail"]],
            "vine_to_trellis_contacts":sum(len(contacts[i]&(stakes|rails)) for i in vines),
            "fruit_geometry":[shapes[i]["shape"] for i in slots["fruit"]],
            "fruit_visibility":visible_stripes(faces,materials,[shapes[i]["indices"] for i in slots["fruit"]])}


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
    require({material_role(label) for label in labels} == {"bamboo","vine","leaf","peduncle","fruit"}, "missing cucumber or trellis material category")
    for swatch in swatches:
        pbr = swatch["pbrMetallicRoughness"]
        rgba = pbr["baseColorFactor"]
        if swatch["name"] in {"CucumberFruit","CucumberFruitStripe"}:
            require(rgba[1]>rgba[0] and rgba[1]>rgba[2],"cucumber fruit/stripe should be genuinely green")
        require(swatch.get("alphaMode","OPAQUE") == "OPAQUE" and len(rgba) == 4
                and all(math.isfinite(v) and 0<=v<=1 for v in rgba) and rgba[3]>=.999
                and .85<=pbr.get("roughnessFactor",1.)<=1 and 0<=pbr.get("metallicFactor",1.)<=.05
                and swatch.get("emissiveFactor",[0,0,0]) == [0,0,0], "materials must be opaque, matte and unlit by emission")
    colors={swatch["name"]:swatch["pbrMetallicRoughness"]["baseColorFactor"] for swatch in swatches}
    require(colors["CucumberFruitStripe"][1]-colors["CucumberFruit"][1]>=.06,
            "longitudinal stripe swatch lacks actual pale-green contrast")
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
            f"ground Y=0 or small trellis span outside envelope: {low} .. {high}")
    require(all(abs((low[i]+high[i])/2) <= CENTRE_TOLERANCE for i in (0,2)), "horizontal envelope is off-center")
    return {"sha256":hashlib.sha256(blob).hexdigest(),"bytes":len(blob),"low":low,"high":high,"spans":spans,
            "triangles":len(faces),"materials":len(swatches), **assembly(faces,materials)}


def verify_native(blob, info, args):
    exe = shutil.which(os.path.expanduser(args.godot))
    require(exe is not None, "Godot 4.7.2 missing; specify --godot")
    with tempfile.TemporaryDirectory(prefix="vac-cucumber-") as tmp:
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
        native = native.replace("FARMER_WORK_SHIRT","CUCUMBER")
        (project / "verify.gd").write_text(native,encoding="utf-8")
        env = dict(os.environ)
        for key in ("XDG_CACHE_HOME","XDG_CONFIG_HOME","XDG_DATA_HOME"):
            env[key] = str(root/key)
        env["VAC_WORK_SHIRT_RAW_TRIANGLES"] = str(info["triangles"])
        env["VAC_WORK_SHIRT_RAW_MATERIALS"] = str(info["materials"])
        cmd = [str(Path(exe).resolve()),"--headless","--path",str(project)]
        log = lambda name: args.logs_dir/name if args.logs_dir else None
        run([*cmd,"--editor","--import"],env,log("import.log"))
        run([*cmd,"--script","res://verify.gd"],env,log("instance.log"),"CUCUMBER_IMPORT_SMOKE PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glb",type=Path)
    parser.add_argument("--godot",default=os.getenv("GODOT_BIN","godot"))
    parser.add_argument("--logs-dir",type=Path)
    args = parser.parse_args()
    try:
        blob = args.glb.read_bytes()
        info = verify_raw(blob)
        print("CUCUMBER_RAW",json.dumps(info, sort_keys=True),flush=True)
        if args.logs_dir:
            args.logs_dir.mkdir(parents=True,exist_ok=True)
        verify_native(blob,info,args)
        return 0
    except (OSError,ValueError,TypeError,AttributeError,KeyError,IndexError,struct.error,subprocess.SubprocessError) as error:
        print(f"QA_FAIL {error}",file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
