#!/usr/bin/env python3
"""Independently import a Áo nâu VAC (game prop) GLB in a disposable Godot 4.7.2 project."""

import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile


GODOT_ERROR = re.compile(r"^(?:ERROR:|SCRIPT ERROR:|Parse Error:|QA_FAIL\b)", re.M)
PROJECT = """config_version=5
[application]
config/name="VAC independent Áo nâu VAC (game prop) GLB check"
[rendering]
renderer/rendering_method="gl_compatibility"
renderer/rendering_method.mobile="gl_compatibility"
"""


NATIVE_CHECK = r"""
extends SceneTree

const MAX_TRIANGLES := 650
const MIN_SIZE := Vector3(0.52, 0.52, 0.35)
const MAX_SIZE := Vector3(0.52, 0.52, 0.35)
const SIZE_EPSILON := 0.003
const FLOOR_EPSILON := 0.00001
var errors := 0


func _initialize() -> void:
	call_deferred("check_asset")


func require(condition: bool, description: String) -> void:
	if not condition:
		errors += 1
		printerr("QA_FAIL ", description)


func vec(v: Vector3) -> Array[float]:
	return [snappedf(v.x, 0.000001), snappedf(v.y, 0.000001), snappedf(v.z, 0.000001)]


func scan(node: Node, info: Dictionary) -> void:
	if node is CollisionObject3D or node is CollisionShape3D or node is CollisionPolygon3D:
		info.colliders += 1
	if node is Skeleton3D:
		info.rigs += 1
	if node is AnimationPlayer or node is AnimationTree:
		info.animations += 1
	if node is Light3D or node is GPUParticles3D or node is CPUParticles3D or node is Camera3D:
		info.effects += 1
	if node is MeshInstance3D:
		var instance := node as MeshInstance3D
		if instance.skin != null:
			info.rigs += 1
		if instance.mesh != null:
			info.mesh_instances += 1
			if instance.is_visible_in_tree():
				info.visible_meshes += 1
				info.bounds = instance.global_transform * instance.get_aabb()
				info.mesh_transform_identity = instance.global_transform.is_equal_approx(Transform3D.IDENTITY)
				var mesh: Mesh = instance.mesh
				info.imported_node = str(instance.name)
				info.imported_resource = mesh.resource_name
				var faces := mesh.get_faces()
				require(faces.size() > 0 and faces.size() % 3 == 0, "triangle geometry missing")
				info.triangles = int(faces.size() / 3.0)
				for vertex in faces:
					if not vertex.is_finite():
						require(false, "nonfinite mesh vertex")
						break
				info.surfaces = mesh.get_surface_count()
				for surface_idx in range(info.surfaces):
					var surface := mesh.surface_get_material(surface_idx)
					require(surface is BaseMaterial3D, "mesh surface lacks standard matte material")
					if surface is BaseMaterial3D:
						require(not surface.emission_enabled and surface.roughness >= 0.85 and surface.metallic <= 0.05,
							"mesh surface is not a low-glare matte material")
						require(surface.transparency == BaseMaterial3D.TRANSPARENCY_DISABLED and surface.albedo_color.a >= 0.999,
							"mesh surface is not opaque")
						info.materials[surface.get_instance_id()] = surface.resource_name
	for child in node.get_children():
		scan(child, info)


func check_asset() -> void:
	var engine := Engine.get_version_info()
	require(engine.major == 4 and engine.minor == 7 and engine.patch == 2 and engine.status == "stable", "expected stable Godot 4.7.2")
	var packed := load("res://farmer_work_shirt.glb") as PackedScene
	if packed == null:
		require(false, "GLB did not import as PackedScene")
		quit(1)
		return
	var model := packed.instantiate() as Node3D
	if model == null:
		require(false, "GLB did not instantiate as Node3D")
		quit(1)
		return
	root.add_child(model)
	var info := {
		"mesh_instances":0,"visible_meshes":0,"bounds":AABB(),"triangles":0,
		"colliders":0,"rigs":0,"animations":0,"effects":0,"surfaces":0,"materials":{},
		"imported_node":"","imported_resource":"","mesh_transform_identity":false,
	}
	scan(model, info)
	var bounds: AABB = info.bounds
	var size := bounds.size
	var center := bounds.get_center()
	var identity := model.transform.is_equal_approx(Transform3D.IDENTITY)
	require(identity and info.mesh_transform_identity, "root or mesh transform is not identity")
	require(info.imported_node == "FarmerWorkShirt", "imported visible node must be named FarmerWorkShirt")
	require(info.mesh_instances == 1 and info.visible_meshes == 1, "expected exactly one visible mesh instance")
	require(info.colliders == 0 and info.rigs == 0 and info.animations == 0 and info.effects == 0,
		"unexpected collider, rig, animation, camera, or effect")
	require(info.surfaces > 0 and info.materials.size() >= 1, "expected opaque matte materials")
	require(size.is_finite() and center.is_finite(), "nonfinite envelope")
	for axis in range(3):
		require(size[axis] >= MIN_SIZE[axis] - SIZE_EPSILON and size[axis] <= MAX_SIZE[axis] + SIZE_EPSILON,
			"envelope %s span is outside the agreed contract" % ["X", "Y", "Z"][axis])
	require(absf(center.x) <= SIZE_EPSILON and absf(center.z) <= SIZE_EPSILON, "mesh is not horizontally centred on its identity pivot")
	require(absf(bounds.position.y) <= FLOOR_EPSILON, "base not at ground Y=0 ±.00001 scene units")
	require(info.triangles > 0 and info.triangles <= MAX_TRIANGLES, "triangle count must be positive and at most 650")
	require(info.triangles == OS.get_environment("VAC_WORK_SHIRT_RAW_TRIANGLES").to_int(),
		"imported triangle count differs from source")
	require(info.materials.size() == OS.get_environment("VAC_WORK_SHIRT_RAW_MATERIALS").to_int(),
		"imported material count differs from source")
	print("FARMER_WORK_SHIRT_GEOMETRY ", JSON.stringify({
		"bounds_min":vec(bounds.position),"bounds_max":vec(bounds.end),"size_xyz":vec(size),
		"center":vec(center),"identity_root":identity,"identity_mesh_transform":info.mesh_transform_identity,
		"mesh_instances":info.mesh_instances,"imported_node":info.imported_node,"imported_resource":info.imported_resource,
		"materials":info.materials.values(),"triangles":info.triangles,"surfaces":info.surfaces,
		"colliders":info.colliders,"rigs":info.rigs,"animations":info.animations,"effects":info.effects,
	}))
	print("FARMER_WORK_SHIRT_IMPORT_SMOKE ", "PASS" if errors == 0 else "FAIL", " failures=", errors)
	root.remove_child(model)
	model.free()
	quit(mini(errors, 1))
"""

def require(condition, message):
    if not condition:
        raise ValueError(message)


def has_external_uri(item):
    if isinstance(item, dict):
        return any(
            (key.lower() == "uri" and not (isinstance(value, str) and value.lower().startswith("data:")))
            or has_external_uri(value)
            for key, value in item.items()
        )
    return isinstance(item, list) and any(has_external_uri(entry) for entry in item)


def _vectors(doc, binary, index, kind, component_formats):
    access = doc["accessors"][index]
    view = doc["bufferViews"][access["bufferView"]]
    require(access["type"] == kind and access["componentType"] in component_formats
            and "sparse" not in access and view["buffer"] == 0, "invalid work shirt geometry accessor")
    fmt = "<" + component_formats[access["componentType"]] * (3 if kind == "VEC3" else 1)
    size = struct.calcsize(fmt)
    stride = view.get("byteStride", size)
    offset = view.get("byteOffset", 0) + access.get("byteOffset", 0)
    require(stride >= size and access["count"] > 0, "invalid geometry stride/count")
    require(offset + (access["count"] - 1) * stride + size <= len(binary), "geometry exceeds embedded data")
    return [struct.unpack_from(fmt, binary, offset + i * stride) for i in range(access["count"])]


def _cross(a, b):
    x, y, z = a
    u, v, w = b
    return (y * w - z * v, z * u - x * w, x * v - y * u)


def _sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _reached(start, links):
    reached, pending = {start}, [start]
    while pending:
        near = links[pending.pop()] - reached
        reached.update(near)
        pending.extend(near)
    return reached


def surface_hits(faces, names, x, cross_value, depth_axis):
    """Actual axis ray on either XZ (downward) or XY (front-view) plane."""
    cross_axis = 2 if depth_axis == 1 else 1
    found = []
    for (a, b, c), mat in zip(faces, names):
        ux, uc = b[0] - a[0], b[cross_axis] - a[cross_axis]
        vx, vc = c[0] - a[0], c[cross_axis] - a[cross_axis]
        det = ux * vc - uc * vx
        if abs(det) <= 1e-12:
            continue
        dx, dc = x - a[0], cross_value - a[cross_axis]
        u, v = (dx * vc - dc * vx) / det, (ux * dc - uc * dx) / det
        if min(u, v, 1. - u - v) >= -1e-8:
            depth = a[depth_axis] + u * (b[depth_axis] - a[depth_axis]) + v * (c[depth_axis] - a[depth_axis])
            found.append((depth, mat))
    if not found:
        return None, []
    top = max(depth for depth, _ in found)
    return round(top, 6), sorted({mat for depth, mat in found if abs(depth - top) <= 1e-6})


def verify_front_and_neck(faces, names):
    """Verify an outward center seam on +Z and a true recessed +Y neckline."""
    center_y, neck_materials = surface_hits(faces, names, 0., 0., depth_axis=1)
    require(center_y is not None and .415 <= center_y <= .465 and "ShirtNeckShadow" in neck_materials,
            f"center neckline must reach a real shaded recess near Y=.44: {(center_y, neck_materials)}")
    well_y, recess = surface_hits(faces, names, 0., .013, depth_axis=1)
    require(well_y is not None and .415 <= well_y <= .465 and "ShirtNeckShadow" in recess,
            f"offset neckline floor probe must see the recessed interior: {(well_y, recess)}")
    collar = [v[1] for triangle, mat in zip(faces, names) if mat == "ShirtCollar" for v in triangle]
    require(collar and max(collar) >= .51, "neckline rim must retain its raised collar profile")
    seam = []
    for y in (.15, .20, .25, .30, .35, .40):
        z, visible = surface_hits(faces, names, 0., y, depth_axis=2)
        if z is not None and z > .05 and "ShirtPlacket" in visible:
            seam.append({"y": y, "z": z})
    require(len(seam) == 6, f"front +Z rays must see the central placket at six heights: {seam}")
    return {"neckline_center_y": center_y, "neckline_materials": neck_materials, "neckline_offset_floor_y": well_y,
            "collar_top_y": round(max(collar), 6), "placket_front_rays": seam}


def verify_solid(doc, binary):
    """Weld equal positions across faceted GLB material/normal seams."""
    faces, materials = [], []
    for primitive in doc["meshes"][0]["primitives"]:
        require(primitive.get("mode", 4) == 4 and "COLOR_0" not in primitive["attributes"],
                "work shirt must use texture-free triangles without vertex colors")
        pos = _vectors(doc, binary, primitive["attributes"]["POSITION"], "VEC3", {5126: "f"})
        require(all(math.isfinite(n) for v in pos for n in v), "nonfinite source position")
        index = _vectors(doc, binary, primitive["indices"], "SCALAR", {5121: "B", 5123: "H", 5125: "I"})
        require(len(index) % 3 == 0 and {i[0] for i in index} == set(range(len(pos))), "invalid or orphan source vertices")
        verts = [tuple(round(x, 6) for x in pos[i[0]]) for i in index]
        faces.extend(zip(verts[::3], verts[1::3], verts[2::3]))
        materials.extend([doc["materials"][primitive["material"]]["name"]] * (len(verts) // 3))

    require(0 < len(faces) <= 650, "source must contain 1–650 triangles")
    counts = Counter()
    oriented = Counter()
    neighbors = defaultdict(set)
    # The vertex link checks for a pinched surface even with two faces per edge.
    vertex_links = defaultdict(lambda: defaultdict(set))
    seen_faces = set()
    signed_volume = 0.0
    for a, b, c in faces:
        key = tuple(sorted((a, b, c)))
        require(key not in seen_faces, "duplicate welded triangle")
        seen_faces.add(key)
        normal = _cross(_sub(b, a), _sub(c, a))
        require(_dot(normal, normal) > 1e-14, "degenerate welded triangle")
        signed_volume += _dot(a, _cross(b, c)) / 6.0
        for u, v, w in ((a, b, c), (b, c, a), (c, a, b)):
            edge = tuple(sorted((u, v)))
            counts[edge] += 1
            oriented[(u, v)] += 1
            neighbors[u].add(v)
            neighbors[v].add(u)
            vertex_links[u][v].add(w)
            vertex_links[u][w].add(v)
    require(all(n == 2 for n in counts.values()), "not watertight: a welded edge does not have two faces")
    require(all(oriented[(a, b)] == oriented[(b, a)] == 1 for a, b in counts), "inconsistent welded face orientation")
    require(len(_reached(next(iter(neighbors)), neighbors)) == len(neighbors), "work shirt has disconnected geometry")
    require(all(all(len(n) == 2 for n in link.values()) and len(_reached(next(iter(link)), link)) == len(link)
                for link in vertex_links.values()), "pinched nonmanifold vertex")
    axes = list(zip(*neighbors))
    low, high = tuple(map(min, axes)), tuple(map(max, axes))
    span = _sub(high, low)
    require(abs(low[1]) <= 1e-5 and abs(low[0] + high[0]) <= 2e-4 and
            abs(low[2] + high[2]) <= 2e-4, "raw model is not floor-grounded and centered")
    require(all(abs(value - target) <= .003 for value, target in zip(span, (.52, .52, .35))),
            f"source geometry exceeds .003 m envelope tolerance: {span}")
    euler = len(neighbors) - len(counts) + len(faces)
    require(euler <= 2 and euler % 2 == 0, "invalid Euler characteristic for a closed orientable work shirt")
    require(signed_volume > 1e-8, "closed work shirt must have positive outward signed volume")
    return {"connected_components": 1, "triangles": len(faces), "welded_vertices": len(neighbors),
            "welded_edges": len(counts), "euler": euler, "signed_volume": round(signed_volume, 8), "bounds_min": low, "bounds_max": high,
            "span": span, "front_and_neck": verify_front_and_neck(faces, materials)}


def verify_container(path):
    data = path.read_bytes()
    require(20 <= len(data) < 60 * 1024, "GLB size must be below 60 KiB")
    magic, version, size = struct.unpack_from("<4sII", data)
    require(magic == b"glTF" and version == 2 and size == len(data), "not a complete GLB v2")
    cursor = 12
    chunks = []
    while cursor < size:
        require(size - cursor >= 8, "truncated GLB chunk header")
        length, kind = struct.unpack_from("<I4s", data, cursor)
        cursor += 8
        require(length % 4 == 0 and cursor + length <= size, "invalid GLB chunk length")
        chunks.append((kind, data[cursor:cursor + length]))
        cursor += length
    require(len(chunks) == 2 and chunks[0][0] == b"JSON" and chunks[1][0] == b"BIN\0", "missing embedded GLB chunks")
    doc = json.loads(chunks[0][1])
    require(isinstance(doc, dict), "glTF JSON root must be an object")
    require(doc.get("asset", {}).get("version") == "2.0", "not a glTF v2 asset")
    meshes = doc.get("meshes", [])
    require(len(meshes) == 1 and meshes[0].get("name") == "FarmerWorkShirt", "expected one glTF mesh named FarmerWorkShirt")
    mesh_nodes = [node for node in doc.get("nodes", []) if "mesh" in node]
    require(len(mesh_nodes) == 1 and mesh_nodes[0].get("mesh") == 0, "expected one node referencing FarmerWorkShirt")
    require(len(doc.get("nodes", [])) == 1 and mesh_nodes[0].get("name") == "FarmerWorkShirt" and
            not mesh_nodes[0].get("children"), "expected one standalone FarmerWorkShirt node")
    require(len(doc.get("scenes", [])) == 1 and doc["scenes"][0].get("nodes") == [0] and
            doc.get("scene", 0) == 0, "expected a single standalone scene rooted at FarmerWorkShirt")
    node = mesh_nodes[0]
    require("matrix" not in node and
            tuple(node.get("translation", (0., 0., 0.))) == (0., 0., 0.) and
            tuple(node.get("rotation", (0., 0., 0., 1.))) == (0., 0., 0., 1.) and
            tuple(node.get("scale", (1., 1., 1.))) == (1., 1., 1.), "raw GLB node is not identity")
    require(not doc.get("cameras"), "standalone prop unexpectedly includes a camera")
    require(not doc.get("skins") and not doc.get("animations"), "source GLB contains rig or animation")
    require(not has_external_uri(doc), "GLB has a nonembedded URI")
    allowed_extensions = {"KHR_materials_specular"}
    require(set(doc.get("extensionsUsed", [])) <= allowed_extensions and
            set(doc.get("extensionsRequired", [])) <= allowed_extensions and
            not doc.get("extensions"), "unexpected GLB extension (only material specular is allowed)")
    require(not doc.get("images") and not doc.get("textures"), "expected texture-free GLB")
    materials = doc.get("materials", [])
    require(materials, "expected source materials")
    require(all(m.get("alphaMode", "OPAQUE") == "OPAQUE" for m in materials), "materials must be opaque")
    for material in materials:
        pbr = material.get("pbrMetallicRoughness", {})
        rgba = pbr.get("baseColorFactor", [])
        require(len(rgba) == 4 and all(math.isfinite(c) for c in rgba) and rgba[3] >= .999 and
                all(0. <= c <= 1. for c in rgba),
                "expected a opaque clothing swatches")
        require(.85 <= pbr.get("roughnessFactor", 1.) <= 1. and 0. <= pbr.get("metallicFactor", 1.) <= .05 and
                material.get("emissiveFactor", [0., 0., 0.]) == [0., 0., 0.],
                "shirt must be matte and non-emissive")
    solid = verify_solid(doc, chunks[1][1])
    print("FARMER_WORK_SHIRT_SOLID", json.dumps(solid, sort_keys=True))
    return data, {
        "solid": solid,
        "sha256": hashlib.sha256(data).hexdigest(),
        "bytes": len(data),
        "meshes": len(meshes),
        "mesh_name": meshes[0]["name"],
        "mesh_node_name": mesh_nodes[0].get("name"),
        "materials": len(doc.get("materials", [])),
        "embedded_images": len(doc.get("images", [])),
        "external_refs": 0,
    }


def run(args, env, log, success_marker=None):
    process = subprocess.run(
        args,
        env=env,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=60,
        check=False,
    )
    text = process.stdout
    if log is not None:
        log.write_text(text, encoding="utf-8")
    print(text, end="" if text.endswith("\n") else "\n")
    require(process.returncode == 0 and not GODOT_ERROR.search(text), f"Godot step failed ({process.returncode})")
    if success_marker is not None:
        require(success_marker in text, "Godot did not finish its validation")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glb", type=Path)
    parser.add_argument("--godot", default=os.getenv("GODOT_BIN", "godot"), help="Godot 4.7.2 executable")
    parser.add_argument("--logs-dir", type=Path, help="optional output directory for raw logs, separate from the game")
    args = parser.parse_args()
    try:
        data, info = verify_container(args.glb)
        print("GLB_CONTAINER", json.dumps(info, sort_keys=True))
        godot = shutil.which(os.path.expanduser(args.godot))
        require(godot is not None, "Godot binary not found; use --godot")
        godot = str(Path(godot).resolve())
        if args.logs_dir:
            args.logs_dir.mkdir(parents=True, exist_ok=True)
            (args.logs_dir / "container.json").write_text(json.dumps(info, sort_keys=True) + "\n", encoding="utf-8")
        with tempfile.TemporaryDirectory(prefix="vac-htx-wood-post-import-") as td:
            root = Path(td)
            work = root / "project"
            work.mkdir()
            (work / "project.godot").write_text(PROJECT, encoding="utf-8")
            (work / "farmer_work_shirt.glb").write_bytes(data)
            (work / "check_farmer_work_shirt.gd").write_text(NATIVE_CHECK, encoding="utf-8")
            env = dict(os.environ)
            for env_name, dirname in (
                ("XDG_CACHE_HOME", "cache"), ("XDG_CONFIG_HOME", "config"), ("XDG_DATA_HOME", "data")
            ):
                (root / dirname).mkdir()
                env[env_name] = str(root / dirname)
            env["VAC_WORK_SHIRT_RAW_TRIANGLES"] = str(info["solid"]["triangles"])
            env["VAC_WORK_SHIRT_RAW_MATERIALS"] = str(info["materials"])
            cmd = [godot, "--headless", "--path", str(work)]
            run([*cmd, "--editor", "--import"], env, args.logs_dir / "import.log" if args.logs_dir else None)
            run(
                [*cmd, "--script", "res://check_farmer_work_shirt.gd"], env,
                args.logs_dir / "instantiate.log" if args.logs_dir else None,
                success_marker="FARMER_WORK_SHIRT_IMPORT_SMOKE PASS",
            )
        return 0
    except (OSError, ValueError, TypeError, AttributeError, KeyError, IndexError, struct.error, subprocess.SubprocessError) as error:
        print(f"QA_FAIL {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
