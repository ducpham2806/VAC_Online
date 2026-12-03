extends SceneTree

const CLIP := "ReedWind"
var failures := 0

func _initialize() -> void:
	call_deferred("_probe")

func require(value: bool, detail: String) -> void:
	if not value:
		failures += 1
		printerr("QA_FAIL ", detail)

func vec(a: Array) -> Vector3:
	return Vector3(float(a[0]), float(a[1]), float(a[2]))

func readable(v: Vector3) -> Array[float]:
	return [snappedf(v.x, .000001), snappedf(v.y, .000001), snappedf(v.z, .000001)]

func _probe() -> void:
	var info := Engine.get_version_info()
	require(info.major == 4 and info.minor == 7 and info.patch == 2 and info.status == "stable", "requires Godot 4.7.2 stable")
	var expected: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://expect.json"))
	var resource := load("res://pond_reed_wind.glb") as PackedScene
	if resource == null:
		require(false, "imported asset is not PackedScene")
		quit(1)
		return
	var model := resource.instantiate() as Node3D
	if model == null:
		require(false, "asset did not instantiate as a 3D scene")
		quit(1)
		return
	root.add_child(model)
	var meshes := model.find_children("*", "MeshInstance3D", true, false)
	var players := model.find_children("*", "AnimationPlayer", true, false)
	if meshes.size() != 1 or players.size() != 1:
		require(false, "expected one mesh instance and one imported player")
		quit(1)
		return
	var visual := meshes[0] as MeshInstance3D
	var player := players[0] as AnimationPlayer
	var mesh := visual.mesh as ArrayMesh
	require(visual.name == "PondReedWind" and visual.skin == null and mesh != null and
		model.transform.is_equal_approx(Transform3D.IDENTITY) and
		visual.global_transform.is_equal_approx(Transform3D.IDENTITY), "expected one identity unskinned reed mesh")
	for kind in ["Skeleton3D", "CollisionObject3D", "CollisionShape3D", "CollisionPolygon3D", "Light3D", "Camera3D"]:
		require(model.find_children("*", kind, true, false).is_empty(), "unexpected imported extra: " + kind)
	if mesh == null or mesh.get_blend_shape_count() != 2 or not player.has_animation(CLIP):
		require(false, "missing actual imported shape arrays or ReedWind")
		quit(1)
		return
	require(mesh.get_faces().size() == int(expected.triangles) * 3 and mesh.get_surface_count() == int(expected.material_count),
		"imported neutral triangle/surface count differs")
	var names := [str(mesh.get_blend_shape_name(0)), str(mesh.get_blend_shape_name(1))]
	require(names == expected.morph_names, "imported shape names/order differ")
	var animation := player.get_animation(CLIP)
	require(absf(animation.length - 2.4) <= .0001 and animation.get_track_count() == 2, "unexpected native clip length/track count")
	for track in range(animation.get_track_count()):
		var path := str(animation.track_get_path(track))
		require(animation.track_get_type(track) == Animation.TYPE_BLEND_SHAPE and
			(path.ends_with(":BendLeft") or path.ends_with(":BendRight")), "imported track is not a weight track: " + path)

	var static_tip := vec(expected.tip)
	var requested := [vec(expected.target_tip_deltas[0]), vec(expected.target_tip_deltas[1])]
	var native_tip: Array[Vector3] = []
	var anchored := 0
	var normalized := mesh.blend_shape_mode == Mesh.BLEND_SHAPE_MODE_NORMALIZED
	for surface in range(mesh.get_surface_count()):
		var arrays := mesh.surface_get_arrays(surface)
		var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var shapes := mesh.surface_get_blend_shape_arrays(surface)
		if shapes.size() != 2:
			require(false, "missing actual imported shape vectors on a material surface")
			continue
		var left: PackedVector3Array = shapes[0][Mesh.ARRAY_VERTEX]
		var right: PackedVector3Array = shapes[1][Mesh.ARRAY_VERTEX]
		if left.size() != vertices.size() or right.size() != vertices.size():
			require(false, "actual imported shape vector count differs")
			continue
		for id in range(vertices.size()):
			var neutral := vertices[id]
			var l := left[id] - neutral if normalized else left[id]
			var r := right[id] - neutral if normalized else right[id]
			if neutral.y <= .080001:
				anchored += 1
				require(l.length() <= .00001 and r.length() <= .00001, "native imported root vertex moves")
			if neutral.distance_to(static_tip) <= .00001:
				require(l.distance_to(requested[0]) <= .00001 and r.distance_to(requested[1]) <= .00001,
					"actual imported tall tip shape differs from binary probe")
				native_tip = [l, r]
	require(anchored > 0 and native_tip.size() == 2, "did not find root/tip native witnesses")
	if native_tip.size() != 2:
		quit(1)
		return

	var states: Array[Dictionary] = []
	for repeat in range(2):
		player.play(CLIP)
		for frame: Dictionary in expected.frames:
			player.seek(float(frame.time), true)
			var w0 := visual.get_blend_shape_value(0)
			var w1 := visual.get_blend_shape_value(1)
			require(absf(w0 - float(frame.weights[0])) <= .0001 and absf(w1 - float(frame.weights[1])) <= .0001,
				"native seek produced different weights at %s" % frame.time)
			require(model.transform.is_equal_approx(Transform3D.IDENTITY) and
				visual.global_transform.is_equal_approx(Transform3D.IDENTITY), "whole root or mesh transform moves")
			var actual_delta := native_tip[0] * w0 + native_tip[1] * w1
			require(actual_delta.distance_to(vec(frame.tip_delta)) <= .0001, "effective imported tip changes at seek")
			states.append({"round": repeat, "time": frame.time, "weights": [w0, w1], "tip_delta": readable(actual_delta)})
		player.stop()
	print("POND_REED_WIND_NATIVE ", JSON.stringify({
		"length": animation.length, "loop_mode": animation.loop_mode, "autoplay": str(player.autoplay),
		"blend_mode_normalized": normalized, "native_anchor_slots": anchored, "actual_tip_deltas": [readable(native_tip[0]), readable(native_tip[1])],
		"states": states,
	}))
	print("POND_REED_WIND_IMPORT_SMOKE ", "PASS" if failures == 0 else "FAIL")
	quit(0 if failures == 0 else 1)
