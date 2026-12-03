extends SceneTree

const EPS := 0.001
var failures := 0


func _initialize() -> void:
	check_asset.call_deferred()


func require(condition: bool, message: String) -> void:
	if not condition:
		failures += 1
		printerr("QA_FAIL ", message)


func blade_distance(hoe: MeshInstance3D, point: Vector3) -> float:
	var closest := INF
	if hoe.mesh == null:
		return closest
	for i in hoe.mesh.get_surface_count():
		var material := hoe.mesh.surface_get_material(i)
		if material != null and material.resource_name == "SlateFace":
			var vertices: PackedVector3Array = hoe.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]
			for vertex in vertices:
				closest = minf(closest, point.distance_to(hoe.to_global(vertex)))
	return closest


func exercise(player: AnimationPlayer, frame: Node3D, grip: Node3D, tip: Node3D, hoe: MeshInstance3D) -> void:
	var clip := player.get_animation("HoeStrike")
	require(absf(clip.length - 1.0) < EPS, "HoeStrike duration must be one second")
	var rest_root := frame.global_transform
	player.play("HoeStrike")
	player.advance(0)
	var rest_grip := grip.global_transform
	var points: Array[Vector3] = []
	var angles: Array[float] = []
	for t: float in [0.0, 0.3, 0.6, 1.0]:
		player.seek(t, true)
		require(frame.global_transform.is_equal_approx(rest_root), "asset root moved at %s s" % t)
		require(grip.global_position.is_equal_approx(rest_grip.origin), "grip slipped at %s s" % t)
		require(blade_distance(hoe, tip.global_position) < EPS, "BladeTip detached from SlateFace at %s s" % t)
		points.append(tip.global_position)
		var angle := rest_grip.basis.get_rotation_quaternion().angle_to(grip.global_basis.get_rotation_quaternion())
		angles.append(angle)
		print("HOE_SAMPLE t=", t, " grip=", grip.global_position, " blade_tip=", tip.global_position, " angle_deg=", rad_to_deg(angle))
	require(angles[1] > EPS and angles[2] > EPS, "grip must rotate in lift and strike poses")
	require(points[1].y > points[0].y + EPS, "blade tip must rise during lift")
	require(points[2].y < points[0].y - EPS, "strike must carry the blade tip below its rest height")
	require(grip.global_transform.is_equal_approx(rest_grip) and points[3].is_equal_approx(points[0]), "hoe must return to rest")
	print("HOE_CLIP length=", clip.length)


func check_asset() -> void:
	var version := Engine.get_version_info()
	require(version.major == 4 and version.minor == 7 and version.patch == 2, "expected Godot 4.7.2")
	var args := OS.get_cmdline_user_args()
	var path := args[0] if not args.is_empty() else "res://garden_hoe_strike.glb"
	var scene := load(path) as PackedScene
	if scene == null:
		printerr("QA_FAIL model did not import")
		quit(1)
		return
	var model := scene.instantiate() as Node3D
	if model == null:
		printerr("QA_FAIL model root is not 3D")
		quit(1)
		return
	root.add_child(model)
	var frame := model if model.name == &"GardenHoeStrike" else model.find_child("GardenHoeStrike", true, false) as Node3D
	var grip := model.find_child("GripPivot", true, false) as Node3D
	var tip := model.find_child("BladeTip", true, false) as Node3D
	var hoe := model.find_child("GardenHoe", true, false) as MeshInstance3D
	var player: AnimationPlayer
	for node in model.find_children("*", "AnimationPlayer", true, false):
		if (node as AnimationPlayer).has_animation("HoeStrike"):
			player = node as AnimationPlayer
			break
	require(frame != null and grip != null and frame.is_ancestor_of(grip), "missing GardenHoeStrike / GripPivot hierarchy")
	require(grip != null and tip != null and grip.is_ancestor_of(tip), "missing BladeTip under GripPivot")
	require(grip != null and hoe != null and grip.is_ancestor_of(hoe), "missing GardenHoe mesh under GripPivot")
	require(player != null, "missing imported HoeStrike clip")
	if failures == 0:
		exercise(player, frame, grip, tip, hoe)
	model.free()
	print("GARDEN_HOE_STRIKE ", "PASS" if failures == 0 else "FAIL", " failures=", failures)
	quit(0 if failures == 0 else 1)
