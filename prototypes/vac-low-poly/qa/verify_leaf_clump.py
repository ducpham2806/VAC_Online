#!/usr/bin/env python3
"""Independently import a Bụi lá trang trí (game prop) GLB in a disposable Godot 4.7.2 project."""

import argparse
from collections import deque
import hashlib
import json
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
config/name="VAC independent Bụi lá trang trí (game prop) GLB check"
[rendering]
renderer/rendering_method="gl_compatibility"
renderer/rendering_method.mobile="gl_compatibility"
"""


NATIVE_CHECK = r"""
extends SceneTree

const MAX_TRIANGLES := 600
const MIN_SIZE := Vector3(0.0, 0.33, 0.0)
const MAX_SIZE := Vector3(0.46, 0.44, 0.46)
const SIZE_EPSILON := 0.00001
const FLOOR_EPSILON := 0.002
const BLADE_NAMES := ["bladea", "bladeb", "bladec"]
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
						require(not surface.emission_enabled and surface.roughness >= 0.6 and surface.metallic <= 0.3,
							"mesh surface is not a low-glare matte material")
						require(surface.transparency == BaseMaterial3D.TRANSPARENCY_DISABLED and surface.albedo_color.a >= 0.999,
							"mesh surface is not opaque")
						info.materials[surface.get_instance_id()] = surface.resource_name
						var mat_name := surface.resource_name.to_lower()
						var arrays := mesh.surface_get_arrays(surface_idx)
						var index_count: int = arrays[Mesh.ARRAY_INDEX].size() if arrays[Mesh.ARRAY_INDEX] != null else 0
						var total: int = index_count if index_count > 0 else arrays[Mesh.ARRAY_VERTEX].size()
						if mat_name in BLADE_NAMES:
							info.parts[mat_name] += int(total / 3.0)
							var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
							var blade: PackedVector3Array = info.blade_vertices[mat_name]
							if index_count > 0:
								for index in arrays[Mesh.ARRAY_INDEX]:
									blade.append(points[index])
							else:
								blade.append_array(points)
							info.blade_vertices[mat_name] = blade
	for child in node.get_children():
		scan(child, info)


func check_asset() -> void:
	var engine := Engine.get_version_info()
	require(engine.major == 4 and engine.minor == 7 and engine.patch == 2 and engine.status == "stable", "expected stable Godot 4.7.2")
	var packed := load("res://leaf_clump.glb") as PackedScene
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
		"imported_node":"","imported_resource":"","mesh_transform_identity":false, "parts":{"bladea":0,"bladeb":0,"bladec":0},
		"blade_vertices":{"bladea":PackedVector3Array(),"bladeb":PackedVector3Array(),"bladec":PackedVector3Array()},
	}
	scan(model, info)
	var bounds: AABB = info.bounds
	var size := bounds.size
	var center := bounds.get_center()
	var identity := model.transform.is_equal_approx(Transform3D.IDENTITY)
	require(identity and info.mesh_transform_identity, "root or mesh transform is not identity")
	require(info.imported_node == "LeafClump", "imported visible node must be named LeafClump")
	require(info.mesh_instances == 1 and info.visible_meshes == 1, "expected exactly one visible mesh instance")
	require(info.colliders == 0 and info.rigs == 0 and info.animations == 0 and info.effects == 0,
		"unexpected collider, rig, animation, camera, or effect")
	require(info.surfaces > 0 and info.materials.size() >= 3 and info.materials.size() <= 8, "expected three to eight opaque matte materials")
	var blade_centres: Dictionary = {}
	var blade_sizes: Dictionary = {}
	for label in BLADE_NAMES:
		require(info.parts[label] > 0, "no imported triangles assigned to %s" % label)
		var points: PackedVector3Array = info.blade_vertices[label]
		if points.is_empty():
			continue
		var extent := AABB(points[0], Vector3.ZERO)
		for point in points:
			extent = extent.expand(point)
		require(Vector2(extent.size.x, extent.size.z).length() > 0.05, "%s is not a broad blade" % label)
		var position := extent.get_center()
		for other in blade_centres:
			var offset: Vector3 = position - blade_centres[other]
			require(Vector2(offset.x, offset.z).length() > 0.02, "%s and %s are not spatially distinct" % [label, other])
		blade_centres[label] = position
		blade_sizes[label] = vec(extent.size)
	require(size.is_finite() and center.is_finite(), "nonfinite envelope")
	for axis in range(3):
		require(size[axis] >= MIN_SIZE[axis] - SIZE_EPSILON and size[axis] <= MAX_SIZE[axis] + SIZE_EPSILON,
			"envelope %s span is outside the agreed contract" % ["X", "Y", "Z"][axis])
	require(absf(bounds.position.y) <= FLOOR_EPSILON, "base not at ground Y=0 ±.002 m")
	require(info.triangles > 0 and info.triangles <= MAX_TRIANGLES, "triangle count exceeds the 600-budget or is empty")
	print("LEAF_CLUMP_GEOMETRY ", JSON.stringify({
		"bounds_min":vec(bounds.position),"bounds_max":vec(bounds.end),"size_xyz":vec(size),
		"center":vec(center),"identity_root":identity,"identity_mesh_transform":info.mesh_transform_identity,
		"mesh_instances":info.mesh_instances,"imported_node":info.imported_node,"imported_resource":info.imported_resource,
		"materials":info.materials.values(),"triangles":info.triangles,"surfaces":info.surfaces,"blade_triangles":info.parts,"blade_sizes":blade_sizes,
		"colliders":info.colliders,"rigs":info.rigs,"animations":info.animations,"effects":info.effects,
	}))
	print("LEAF_CLUMP_IMPORT_SMOKE ", "PASS" if errors == 0 else "FAIL", " failures=", errors)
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
            and "sparse" not in access and view["buffer"] == 0, "invalid blade/stem geometry accessor")
    fmt = "<" + component_formats[access["componentType"]] * (3 if kind == "VEC3" else 1)
    size = struct.calcsize(fmt)
    stride = view.get("byteStride", size)
    offset = view.get("byteOffset", 0) + access.get("byteOffset", 0)
    return [struct.unpack_from(fmt, binary, offset + i * stride) for i in range(access["count"])]


def _components(triangles):
    """Weld material/normal splits at identical rounded positions in this asset."""
    adjacency = {}
    for i, triangle in enumerate(triangles):
        for vertex in triangle:
            adjacency.setdefault(vertex, []).append(i)
    unseen = set(range(len(triangles)))
    while unseen:
        pending = deque([unseen.pop()])
        component = []
        while pending:
            tri = triangles[pending.popleft()]
            component.append(tri)
            for vertex in tri:
                for near in adjacency[vertex]:
                    if near in unseen:
                        unseen.remove(near)
                        pending.append(near)
        yield component


def _sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def _cross(a, b):
    x, y, z = a
    u, v, w = b
    return (y * w - z * v, z * u - x * w, x * v - y * u)


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _segment_intersects_triangle(start, end, triangle):
    a, b, c = triangle
    ray, e1, e2 = _sub(end, start), _sub(b, a), _sub(c, a)
    cross = _cross(ray, e2)
    determinant = _dot(e1, cross)
    if abs(determinant) < 1e-10:
        return False
    source = _sub(start, a)
    edge = _cross(source, e1)
    u = _dot(source, cross) / determinant
    v = _dot(ray, edge) / determinant
    t = _dot(e2, edge) / determinant
    return min(u, v, 1 - u - v, t, 1 - t) >= -1e-6


def _edges(triangles):
    return {tuple(sorted(pair)) for a, b, c in triangles for pair in ((a, b), (b, c), (c, a))}


def verify_junctions(doc, binary):
    """A disconnected shell is fine, but each petiole must meet actual leaf geometry."""
    stems = []
    blades = []
    for primitive in doc["meshes"][0]["primitives"]:
        name = doc["materials"][primitive["material"]]["name"].lower()
        if name not in ("stems", "bladea", "bladeb", "bladec", "leafback"):
            continue
        require(primitive.get("mode", 4) == 4, "leaf/stem primitive is not triangles")
        pos = _vectors(doc, binary, primitive["attributes"]["POSITION"], "VEC3", {5126: "f"})
        index = _vectors(doc, binary, primitive["indices"], "SCALAR", {5121: "B", 5123: "H", 5125: "I"})
        require(len(index) % 3 == 0 and all(i[0] < len(pos) for i in index), "invalid leaf/stem triangle indices")
        verts = [tuple(round(x, 7) for x in pos[i[0]]) for i in index]
        (stems if name == "stems" else blades).extend(zip(verts[::3], verts[1::3], verts[2::3]))
    shells = [(min(v[1] for tri in shell for v in tri), shell) for shell in _components(stems)]
    require(len(shells) == 4, "expected one tuft and three petiole shells")
    base_y = min(y for y, _ in shells)
    petioles = [shell for y, shell in shells if y > base_y + 1e-6]
    require(len(petioles) == 3, "expected three petiole shells above the tuft floor")
    petioles.sort(key=lambda shell: max(v[1] for tri in shell for v in tri))
    leaf_edges = _edges(blades)
    joined = [
        any(_segment_intersects_triangle(a, b, t) for a, b in _edges(shell) for t in blades)
        or any(_segment_intersects_triangle(a, b, t) for a, b in leaf_edges for t in shell)
        for shell in petioles
    ]
    print("LEAF_CLUMP_JUNCTIONS", json.dumps({"solid": joined, "petioles": len(petioles)}))
    require(all(joined), "a petiole is detached from actual blade triangles")



def verify_container(path):
    data = path.read_bytes()
    require(20 <= len(data) <= 60_000, "GLB size is outside 20–60000 bytes")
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
    require(len(meshes) == 1 and meshes[0].get("name") == "LeafClump", "expected one glTF mesh named LeafClump")
    mesh_nodes = [node for node in doc.get("nodes", []) if "mesh" in node]
    require(len(mesh_nodes) == 1 and mesh_nodes[0].get("mesh") == 0, "expected one node referencing LeafClump")
    require(len(doc.get("scenes", [])) == 1, "expected a single standalone scene")
    require(not doc.get("cameras"), "standalone prop unexpectedly includes a camera")
    require(not doc.get("skins") and not doc.get("animations"), "source GLB contains rig or animation")
    require(not has_external_uri(doc), "GLB has a nonembedded URI")
    require(not doc.get("extensions", {}).get("KHR_lights_punctual"), "GLB unexpectedly contains an effect light")
    require(not doc.get("images") and not doc.get("textures"), "expected texture-free GLB")
    materials = doc.get("materials", [])
    require(3 <= len(materials) <= 8, "expected three to eight source materials")
    require(all(m.get("alphaMode", "OPAQUE") == "OPAQUE" for m in materials), "materials must be opaque")
    for blade in ("bladea", "bladeb", "bladec"):
        require(any(m.get("name", "").lower() == blade for m in materials),
                f"missing source material {blade}")
    verify_junctions(doc, chunks[1][1])
    return data, {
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
        with tempfile.TemporaryDirectory(prefix="vac-leaf-clump-import-") as td:
            root = Path(td)
            work = root / "project"
            work.mkdir()
            (work / "project.godot").write_text(PROJECT, encoding="utf-8")
            (work / "leaf_clump.glb").write_bytes(data)
            (work / "verify_leaf_clump.gd").write_text(NATIVE_CHECK, encoding="utf-8")
            env = dict(os.environ)
            for env_name, dirname in (
                ("XDG_CACHE_HOME", "cache"), ("XDG_CONFIG_HOME", "config"), ("XDG_DATA_HOME", "data")
            ):
                (root / dirname).mkdir()
                env[env_name] = str(root / dirname)
            cmd = [godot, "--headless", "--path", str(work)]
            run([*cmd, "--editor", "--import"], env, args.logs_dir / "import.log" if args.logs_dir else None)
            run(
                [*cmd, "--script", "res://verify_leaf_clump.gd"], env,
                args.logs_dir / "instantiate.log" if args.logs_dir else None,
                success_marker="LEAF_CLUMP_IMPORT_SMOKE PASS",
            )
        return 0
    except (OSError, ValueError, TypeError, AttributeError, KeyError, IndexError, struct.error, subprocess.SubprocessError) as error:
        print(f"QA_FAIL {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
