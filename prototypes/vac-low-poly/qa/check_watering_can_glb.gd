extends SceneTree

const MAX_SIZE := Vector3(0.65, 0.70, 1.05)
const MAX_TRIANGLES := 1600
const FLOOR_EPSILON := 0.002
const CENTER_EPSILON := 0.02
const OUTER_EPSILON := 0.02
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
	if node is Light3D or node is GPUParticles3D or node is CPUParticles3D:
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
				var mesh: Mesh = instance.mesh
				var triangles := mesh.get_faces()
				require(triangles.size() > 0 and triangles.size() % 3 == 0, "triangle geometry missing")
				info.triangles = int(triangles.size() / 3.0)
				for vertex in triangles:
					if not vertex.is_finite():
						require(false, "nonfinite mesh vertex")
						break
				info.surfaces = mesh.get_surface_count()
				for surface_idx in range(info.surfaces):
					var surface := mesh.surface_get_material(surface_idx)
					require(surface is BaseMaterial3D, "mesh surface lacks standard matte material")
					if surface is BaseMaterial3D:
						require(not surface.emission_enabled and surface.roughness >= 0.5, "mesh surface is not matte/nonemissive")
						info.materials[surface.get_instance_id()] = surface.resource_name
						var label := surface.resource_name.to_lower()
						if label in ["rose", "handle"]:
							var points: PackedVector3Array = mesh.surface_get_arrays(surface_idx)[Mesh.ARRAY_VERTEX]
							var interval: Dictionary = info.markers.get(label, {"count":0,"z_min":INF,"z_max":-INF,"z_sum":0.0})
							for vertex in points:
								var p := instance.global_transform * vertex
								interval.z_min = minf(interval.z_min,p.z)
								interval.z_max = maxf(interval.z_max,p.z)
								interval.z_sum += p.z
								interval.count += 1
							info.markers[label] = interval
	for child in node.get_children():
		scan(child, info)


func check_asset() -> void:
	var engine := Engine.get_version_info()
	require(engine.major == 4 and engine.minor == 7 and engine.patch == 2 and engine.status == "stable", "expected stable Godot 4.7.2")
	var packed := load("res://watering_can.glb") as PackedScene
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
		"colliders":0,"rigs":0,"animations":0,"effects":0,"surfaces":0,"materials":{},"markers":{},
	}
	scan(model, info)
	var bounds: AABB = info.bounds
	var size := bounds.size
	var center := bounds.get_center()
	var identity := model.transform.is_equal_approx(Transform3D.IDENTITY)
	require(identity, "root is not identity")
	require(info.mesh_instances == 1 and info.visible_meshes == 1, "expected exactly one visible mesh instance")
	require(info.colliders == 0 and info.rigs == 0 and info.animations == 0 and info.effects == 0, "unexpected collider, rig, animation, or effect")
	require(info.surfaces >= 2 and info.surfaces <= 4, "expected two to four mesh surfaces")
	require(size.is_finite() and size.x > 0 and size.y > 0 and size.z > 0, "empty or invalid envelope")
	require(size.x <= MAX_SIZE.x and size.y <= MAX_SIZE.y and size.z <= MAX_SIZE.z, "envelope exceeds .65m X / .70m Y / 1.05m Z")
	require(absf(bounds.position.y) <= FLOOR_EPSILON, "base not at ground Y=0 ±.002 m")
	require(absf(center.x) <= CENTER_EPSILON and absf(center.z) <= CENTER_EPSILON, "horizontal anchor not centered")
	require(info.triangles > 0 and info.triangles <= MAX_TRIANGLES, "triangle count out of 1–1600 range")
	var rose: Dictionary = info.markers.get("rose", {"count":0})
	var handle: Dictionary = info.markers.get("handle", {"count":0})
	require(rose.count > 0 and rose.z_min > 0 and absf(rose.z_max - bounds.end.z) <= OUTER_EPSILON,
		"Rose outlet is not on the leading +Z edge")
	require(handle.count > 0 and handle.z_sum / handle.count < 0 and absf(handle.z_min - bounds.position.z) <= OUTER_EPSILON,
		"Handle is not on the trailing -Z edge")
	print("WATERING_CAN_GEOMETRY ", JSON.stringify({
		"bounds_min":vec(bounds.position),"bounds_max":vec(bounds.end),"size_xyz":vec(size),
		"identity_root":identity,"mesh_instances":info.mesh_instances,"materials":info.materials.values(),
		"triangles":info.triangles,"surfaces":info.surfaces,"orientation_surfaces":info.markers,
		"colliders":info.colliders,"rigs":info.rigs,"animations":info.animations,"effects":info.effects,
	}))
	print("WATERING_CAN_IMPORT_SMOKE ", "PASS" if errors == 0 else "FAIL", " failures=", errors)
	root.remove_child(model)
	model.free()
	quit(mini(errors, 1))
