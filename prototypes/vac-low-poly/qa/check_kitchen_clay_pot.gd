extends SceneTree

const EPS := 0.001
var failures := 0


func _initialize() -> void:
	check_asset.call_deferred()


func require(condition: bool, detail: String) -> void:
	if not condition:
		failures += 1
		printerr("QA_FAIL ", detail)


func mesh_bounds(group: Node3D, reference := Transform3D.IDENTITY) -> AABB:
	var meshes := group.find_children("*", "MeshInstance3D", true, false)
	if group is MeshInstance3D:
		meshes.append(group)
	var found := false
	var bounds := AABB()
	for node in meshes:
		var part := node as MeshInstance3D
		if part.mesh == null or not part.is_visible_in_tree():
			continue
		for vertex in part.mesh.get_faces():
			var point := reference * part.to_global(vertex)
			if not found:
				bounds = AABB(point, Vector3.ZERO)
				found = true
			else:
				bounds = bounds.expand(point)
	require(found and bounds.size.is_finite() and bounds.has_volume(), "%s has no visible 3D geometry" % group.name)
	return bounds


func exercise(frame: Node3D, body: Node3D, lid: Node3D, player: AnimationPlayer) -> void:
	var clip := player.get_animation("PotLidLift")
	require(absf(clip.length - 2.0) < EPS, "PotLidLift duration must be 2.0 s")
	player.play("PotLidLift")
	player.advance(0.0)
	player.seek(0.0, true)
	var frame_rest := frame.global_transform
	var body_rest := body.global_transform
	var closed_body := mesh_bounds(body)
	var lid_rest := lid.global_transform
	var closed_lid := mesh_bounds(lid, lid.global_transform.affine_inverse())
	var rim := body.find_child("PotRim", true, false) as Node3D
	require(rim != null, "missing PotRim")
	if rim == null:
		return
	var rim_top := mesh_bounds(rim).end.y
	for t: float in [0.0, 1.0, 2.0]:
		player.seek(t, true)
		var body_box := mesh_bounds(body)
		var lid_box := mesh_bounds(lid)
		var delta := lid.global_position - lid_rest.origin
		var local_lid := mesh_bounds(lid, lid.global_transform.affine_inverse())
		require(frame.global_transform.is_equal_approx(frame_rest), "asset root moved at %s s" % t)
		require(body.global_transform.is_equal_approx(body_rest) and body_box.is_equal_approx(closed_body), "pot body moved at %s s" % t)
		var relative := lid_rest.basis.inverse() * lid.global_basis
		var tilt := rad_to_deg(relative.get_rotation_quaternion().angle_to(Quaternion.IDENTITY))
		require(absf(tilt - (4.0 if t == 1.0 else 0.0)) < 0.1, "unexpected lid tilt at %s s" % t)
		var lift := 0.12 if t == 1.0 else 0.0
		var expected := Vector3.UP * lift
		require(delta.distance_to(expected) < EPS, "incorrect LidPivot displacement at %s s: %s" % [t, delta])
		require(local_lid.is_equal_approx(closed_lid), "lid mesh did not follow pivot at %s s" % t)
		var gap := lid_box.position.y - rim_top
		if t == 1.0:
			require(gap > 0, "midpoint has no clearance between rim and lid")
		else:
			require(absf(gap + 0.002) < EPS, "lid does not seat on rim at %s s" % t)
		print("POT_SAMPLE t=", t, " pivot_delta=", delta, " body_bounds=", body_box, " lid_bounds=", lid_box, " gap_to_rim=", gap, " tilt_deg=", tilt)


func check_asset() -> void:
	var version := Engine.get_version_info()
	require(version.major == 4 and version.minor == 7 and version.patch == 2, "expected Godot 4.7.2")
	var args := OS.get_cmdline_user_args()
	var path := args[0] if not args.is_empty() else "res://kitchen_clay_pot.glb"
	var scene := load(path) as PackedScene
	if scene == null:
		printerr("QA_FAIL GLB did not import")
		quit(1)
		return
	var model := scene.instantiate() as Node3D
	if model == null:
		printerr("QA_FAIL expected Node3D root")
		quit(1)
		return
	root.add_child(model)
	var frame := model if model.name == &"KitchenClayPot" else model.find_child("KitchenClayPot", true, false) as Node3D
	var body := model.find_child("PotBody", true, false) as Node3D
	var lid := model.find_child("LidPivot", true, false) as Node3D
	var player: AnimationPlayer
	for node in model.find_children("*", "AnimationPlayer", true, false):
		if (node as AnimationPlayer).has_animation("PotLidLift"):
			player = node as AnimationPlayer
			break
	require(frame != null and body != null and frame.is_ancestor_of(body), "missing KitchenClayPot / PotBody")
	require(frame != null and lid != null and frame.is_ancestor_of(lid), "missing KitchenClayPot / LidPivot")
	require(player != null, "missing imported PotLidLift clip")
	if failures == 0:
		exercise(frame, body, lid, player)
	model.free()
	print("KITCHEN_CLAY_POT ", "PASS" if failures == 0 else "FAIL", " failures=", failures)
	quit(0 if failures == 0 else 1)
