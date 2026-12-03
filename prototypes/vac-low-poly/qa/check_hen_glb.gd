extends SceneTree

const MAX_SIDE := 1.05
const MAX_TRIANGLES := 2200
const GROUND_TOLERANCE := 0.02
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
		if instance.mesh != null and instance.is_visible_in_tree():
			info.meshes += 1
			var bounds: AABB = instance.global_transform * instance.get_aabb()
			require(bounds.position.is_finite() and bounds.size.is_finite(), "nonfinite mesh bounds")
			var previous: AABB = info.bounds
			info.bounds = previous.merge(bounds) if info.meshes > 1 else bounds
			var mesh: Mesh = instance.mesh
			var faces := mesh.get_faces()
			require(not faces.is_empty() and faces.size() % 3 == 0, "expected finite triangle geometry")
			info.triangles += faces.size() / 3
			for si in range(mesh.get_surface_count()):
				var surface := mesh.surface_get_material(si)
				if surface == null:
					continue
				if surface is BaseMaterial3D and surface.emission_enabled:
					info.emissive += 1
				var name := surface.resource_name
				info.materials[name] = true
				var is_beak := name.to_lower() in ["mo", "beak"]
				var is_foot := name.to_lower() in ["chan", "foot", "feet"]
				if is_beak or is_foot:
					var coords: PackedVector3Array = mesh.surface_get_arrays(si)[Mesh.ARRAY_VERTEX]
					for v in coords:
						var point := instance.global_transform * v
						require(point.is_finite(), "nonfinite beak or foot vertex")
						if is_beak:
							info.beak_count += 1
							info.beak_min_z = minf(info.beak_min_z, point.z)
							info.beak_max_z = maxf(info.beak_max_z, point.z)
						if is_foot:
							info.foot_count += 1
							info.foot_min_y = minf(info.foot_min_y, point.y)
	for child in node.get_children():
		scan(child, info)


func check_asset() -> void:
	var engine := Engine.get_version_info()
	require(engine.major == 4 and engine.minor == 7 and engine.patch == 2 and engine.status == "stable", "expected stable Godot 4.7.2")
	var packed := load("res://ga_ri_hen.glb") as PackedScene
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
		"meshes":0, "bounds":AABB(), "triangles":0, "colliders":0, "rigs":0, "animations":0, "emissive":0,
		"materials":{}, "beak_count":0, "beak_min_z": INF, "beak_max_z": -INF, "foot_count":0, "foot_min_y": INF,
	}
	scan(model, info)
	var bounds: AABB = info.bounds
	var size := bounds.size
	var identity := model.transform.is_equal_approx(Transform3D.IDENTITY)
	require(identity, "root is not identity")
	require(info.meshes == 1, "expected exactly one visible mesh instance")
	require(not info.materials.is_empty(), "no imported material surfaces")
	require(info.colliders == 0 and info.rigs == 0 and info.animations == 0, "unexpected collider, rig or animation")
	require(info.emissive == 0, "unexpected emissive material")
	require(size.is_finite() and size.x > 0 and size.y > 0 and size.z > 0, "empty or invalid envelope")
	require(size.x <= MAX_SIDE and size.y <= MAX_SIDE and size.z <= MAX_SIDE, "envelope exceeds 1.05 m")
	require(absf(bounds.position.y) <= GROUND_TOLERANCE, "feet not at ground Y=0 ±0.02 m")
	require(info.foot_count > 0 and absf(info.foot_min_y) <= GROUND_TOLERANCE, "foot material missing or not grounded")
	require(Vector2(bounds.get_center().x, bounds.get_center().z).length() <= GROUND_TOLERANCE, "horizontal anchor is not centered")
	require(info.triangles > 0 and info.triangles <= MAX_TRIANGLES, "triangle count out of 1–2,200 range")
	require(info.beak_count > 0 and info.beak_min_z > 0 and info.beak_max_z > bounds.get_center().z and absf(info.beak_max_z - bounds.end.z) <= GROUND_TOLERANCE, "beak surface missing or not forward (+Z)")
	print("HEN_GEOMETRY ", JSON.stringify({
		"bounds_min":vec(bounds.position), "bounds_max":vec(bounds.end), "size_xyz":vec(size),
		"identity_root":identity, "mesh_instances":info.meshes, "materials":info.materials.keys(),
		"triangles":info.triangles, "colliders":info.colliders, "rigs":info.rigs, "animations":info.animations,
		"emissive":info.emissive, "beak_vertices":info.beak_count, "beak_min_z":info.beak_min_z if info.beak_count else null,
		"beak_max_z":info.beak_max_z if info.beak_count else null,
		"foot_vertices":info.foot_count, "foot_min_y":info.foot_min_y if info.foot_count else null,
	}))
	print("HEN_IMPORT_SMOKE ", "PASS" if errors == 0 else "FAIL", " failures=", errors)
	root.remove_child(model)
	model.free()
	quit(mini(errors, 1))
