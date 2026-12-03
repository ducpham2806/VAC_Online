extends SceneTree

const DURATION := 2.4
const ANGLE_TOLERANCE := 0.5
var failures := 0


func _initialize() -> void:
	check_asset.call_deferred()


func require(condition: bool, detail: String) -> void:
	if not condition:
		failures += 1
		printerr("QA_FAIL ", detail)


func has_surface(instance: MeshInstance3D, prefix: String) -> bool:
	if instance.mesh == null:
		return false
	for index in instance.mesh.get_surface_count():
		var material := instance.mesh.surface_get_material(index)
		if material != null and material.resource_name.to_lower().begins_with(prefix):
			var vertices: PackedVector3Array = instance.mesh.surface_get_arrays(index)[Mesh.ARRAY_VERTEX]
			if vertices.size() >= 3:
				return true
	return false


func check_sway(clip_player: AnimationPlayer, frame: Node3D, leaf: MeshInstance3D, pivot: Node3D, flower: MeshInstance3D) -> void:
	var clip := clip_player.get_animation("LotusSway")
	require(absf(clip.length - DURATION) < 0.001, "LotusSway duration must be 2.4 seconds")
	clip_player.play("LotusSway")
	clip_player.advance(0)
	clip_player.seek(0, true)
	var fixed_frame := frame.global_transform
	var fixed_leaf := leaf.global_transform
	var rest := pivot.global_transform
	var mount := pivot.global_transform.affine_inverse() * flower.global_transform
	var times := [0.0, 0.6, 1.2, 1.8, DURATION]
	var targets := [0.0, 9.0, 0.0, -9.0, 0.0]
	for i in times.size():
		clip_player.seek(times[i], true)
		require(frame.global_transform.is_equal_approx(fixed_frame), "root moved at %s s" % times[i])
		require(leaf.global_transform.is_equal_approx(fixed_leaf), "leaf moved at %s s" % times[i])
		require(pivot.global_position.is_equal_approx(rest.origin), "flower anchor moved at %s s" % times[i])
		require((pivot.global_transform.affine_inverse() * flower.global_transform).is_equal_approx(mount), "flower slips on pivot at %s s" % times[i])
		var delta := rest.basis.inverse() * pivot.global_basis
		var expected := Quaternion(Vector3.RIGHT, deg_to_rad(targets[i]))
		var error := rad_to_deg(delta.get_rotation_quaternion().angle_to(expected))
		require(error < ANGLE_TOLERANCE, "wrong signed X tilt at %s s (error %s degrees)" % [times[i], error])
		print("LOTUS_SAMPLE t=", times[i], " x_deg=", rad_to_deg(delta.get_euler().x), " anchor=", pivot.global_position)


func check_asset() -> void:
	var version := Engine.get_version_info()
	require(version.major == 4 and version.minor == 7 and version.patch == 2, "expected Godot 4.7.2")
	var args := OS.get_cmdline_user_args()
	var path := args[0] if not args.is_empty() else "res://pond_lotus_sway.glb"
	var packed := load(path) as PackedScene
	if packed == null:
		printerr("QA_FAIL GLB did not import")
		quit(1)
		return
	var model := packed.instantiate() as Node3D
	if model == null:
		printerr("QA_FAIL expected a 3D scene root")
		quit(1)
		return
	root.add_child(model)
	var frame := model if model.name == &"PondLotusSway" else model.find_child("PondLotusSway", true, false) as Node3D
	var leaf := model.find_child("LotusLeaf", true, false) as MeshInstance3D
	var pivot := model.find_child("FlowerPivot", true, false) as Node3D
	var flower := model.find_child("LotusFlower", true, false) as MeshInstance3D
	var player: AnimationPlayer
	for node in model.find_children("*", "AnimationPlayer", true, false):
		if (node as AnimationPlayer).has_animation("LotusSway"):
			player = node as AnimationPlayer
			break
	require(frame != null and pivot != null and frame.is_ancestor_of(pivot), "expected PondLotusSway with FlowerPivot")
	require(leaf != null and frame != null and leaf.get_parent() == frame and has_surface(leaf, "leaf"), "missing static leaf mesh")
	require(flower != null and pivot != null and pivot.is_ancestor_of(flower) and has_surface(flower, "petal"), "missing petal geometry under pivot")
	require(player != null, "missing imported LotusSway clip")
	if failures == 0:
		check_sway(player, frame, leaf, pivot, flower)
	model.free()
	print("POND_LOTUS_SWAY ", "PASS" if failures == 0 else "FAIL", " failures=", failures)
	quit(0 if failures == 0 else 1)
