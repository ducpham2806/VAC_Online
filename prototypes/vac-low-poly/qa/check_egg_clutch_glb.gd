extends SceneTree

const MAX_SIZE := Vector3(0.50, 0.31, 0.30)
const MAX_TRIANGLES := 700
const TOLERANCE := 0.02
const WELD := 0.00001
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
	if node is MeshInstance3D:
		var instance := node as MeshInstance3D
		if instance.skin != null:
			info.rigs += 1
		if instance.mesh != null:
			info.mesh_instances += 1
			if instance.is_visible_in_tree():
				info.visible_meshes += 1
				info.bounds = instance.global_transform * instance.get_aabb()
				var mesh: Mesh = instance.mesh
				for local_position in mesh.get_faces():
					info.faces.append(instance.global_transform * local_position)
				for surface_idx in range(mesh.get_surface_count()):
					var surface := mesh.surface_get_material(surface_idx)
					require(surface is BaseMaterial3D, "mesh surface lacks standard matte material")
					if surface is BaseMaterial3D:
						require(not surface.emission_enabled and surface.metallic <= 0.1 and surface.roughness >= 0.6,
							"mesh surface is not matte")
						info.materials[surface.get_instance_id()] = surface.resource_name
	for child in node.get_children():
		scan(child, info)


func find(parents: Array[int], pos: int) -> int:
	while parents[pos] != pos:
		parents[pos] = parents[parents[pos]]
		pos = parents[pos]
	return pos


func connect_points(parents: Array[int], a: int, b: int) -> void:
	var root_a := find(parents, a)
	var root_b := find(parents, b)
	if root_a != root_b:
		parents[root_b] = root_a


# Godot may split coincident vertices at flat normals or material seams. Join
# their snapped world positions before checking connected mesh and edge counts.
func inspect_shells(faces: PackedVector3Array) -> Dictionary:
	var ids := {}
	var indices: Array[int] = []
	var parents: Array[int] = []
	var edges := {}
	for p in faces:
		if not p.is_finite():
			require(false, "nonfinite triangle position")
			return {"components":[], "bad_edges":0, "vertices":0}
		var key := Vector3i(roundi(p.x / WELD), roundi(p.y / WELD), roundi(p.z / WELD))
		if not ids.has(key):
			var idx := parents.size()
			ids[key] = idx
			parents.append(idx)
		indices.append(ids[key])
	if indices.size() % 3 != 0:
		require(false, "mesh is not triangulated")
		return {"components":[], "bad_edges":0, "vertices":ids.size()}
	for i in range(0, indices.size(), 3):
		var a := indices[i]
		var b := indices[i + 1]
		var c := indices[i + 2]
		require(a != b and b != c and a != c, "collapsed triangle after position weld")
		connect_points(parents, a, b)
		connect_points(parents, b, c)
		for edge in [Vector2i(mini(a,b),maxi(a,b)), Vector2i(mini(b,c),maxi(b,c)), Vector2i(mini(a,c),maxi(a,c))]:
			edges[edge] = edges.get(edge, 0) + 1
	var bad_edges := 0
	for e in edges.values():
		if e != 2:
			bad_edges += 1
	var by_component := {}
	for i in range(0, indices.size(), 3):
		var rep := find(parents, indices[i])
		by_component[rep] = by_component.get(rep, 0) + 1
	var components := by_component.values()
	components.sort()
	return {"components":components, "bad_edges":bad_edges, "vertices":ids.size()}


func check_asset() -> void:
	var engine := Engine.get_version_info()
	require(engine.major == 4 and engine.minor == 7 and engine.patch == 2 and engine.status == "stable", "expected stable Godot 4.7.2")
	var packed := load("res://egg_clutch.glb") as PackedScene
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
		"mesh_instances":0, "visible_meshes":0, "bounds":AABB(), "faces":PackedVector3Array(),
		"colliders":0, "rigs":0, "animations":0, "materials":{},
	}
	scan(model, info)
	var bounds: AABB = info.bounds
	var size := bounds.size
	var center := bounds.get_center()
	var identity := model.transform.is_equal_approx(Transform3D.IDENTITY)
	var triangles: int = info.faces.size() / 3
	var shell := inspect_shells(info.faces)
	require(identity, "root is not identity")
	require(info.mesh_instances == 1 and info.visible_meshes == 1, "expected exactly one visible mesh instance")
	require(info.colliders == 0 and info.rigs == 0 and info.animations == 0, "unexpected collider, rig or animation")
	require(info.materials.size() >= 1 and info.materials.size() <= 2, "expected one or two matte materials")
	require(size.is_finite() and size.x > 0 and size.y > 0 and size.z > 0, "empty or invalid envelope")
	require(size.x <= MAX_SIZE.x and size.y <= MAX_SIZE.y and size.z <= MAX_SIZE.z, "envelope exceeds 0.50m X / 0.31m Y / 0.30m Z")
	require(absf(bounds.position.y) <= TOLERANCE, "feet not at ground Y=0 ±0.02 m")
	require(absf(center.x) <= TOLERANCE and absf(center.z) <= TOLERANCE, "horizontal anchor is not centered")
	require(triangles > 0 and triangles <= MAX_TRIANGLES, "triangle count out of 1–700 range")
	require(shell.components.size() == 2, "expected exactly two disconnected mesh shells")
	require(shell.bad_edges == 0, "shell is open or non-manifold by welded edge counts")
	print("EGG_CLUTCH_GEOMETRY ", JSON.stringify({
		"bounds_min":vec(bounds.position), "bounds_max":vec(bounds.end), "size_xyz":vec(size),
		"identity_root":identity, "mesh_instances":info.mesh_instances, "materials":info.materials.values(),
		"triangles":triangles, "shell_triangles":shell.components, "welded_vertices":shell.vertices,
		"nonmanifold_edges":shell.bad_edges, "colliders":info.colliders, "rigs":info.rigs, "animations":info.animations,
	}))
	print("EGG_CLUTCH_IMPORT_SMOKE ", "PASS" if errors == 0 else "FAIL", " failures=", errors)
	root.remove_child(model)
	model.free()
	quit(mini(errors, 1))
