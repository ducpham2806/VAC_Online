extends SceneTree

const EPS := 0.001
const PLACEMENT := Vector3(0, 0.07, 0)
var failures := 0
var probes := 0


func _initialize() -> void:
	inspect_asset.call_deferred()


func require(ok: bool, message: String) -> void:
	if not ok:
		failures += 1
		printerr("QC_FAIL ", message)


func probe(label: String, x: float, z: float, triangles: PackedVector3Array, expected_y: float = 0.07) -> void:
	var highest := -INF
	for i in range(0, triangles.size(), 3):
		var hit: Variant = Geometry3D.ray_intersects_triangle(Vector3(x, 1, z), Vector3.DOWN,
				triangles[i], triangles[i + 1], triangles[i + 2])
		if hit != null:
			highest = maxf(highest, hit.y)
	probes += 1
	if is_finite(expected_y):
		require(is_finite(highest) and absf(highest - expected_y) < EPS,
				"%s at (%s,%s) world top=%s expected %s" % [label, x, z, highest, expected_y])
	else:
		require(highest == -INF, "%s at (%s,%s) expected clear" % [label, x, z])
	if label != "grid":
		print("FLOOR_PROBE ", label, " x=", x, " z=", z, " world_y=", highest)


func inspect_geometry(model: Node3D, body: MeshInstance3D) -> void:
	model.position = PLACEMENT
	var triangles := PackedVector3Array()
	for point in body.mesh.get_faces():
		var world_point := body.to_global(point)
		require(world_point.is_finite(), "invalid vertex")
		triangles.append(world_point)
	require(not triangles.is_empty(), "missing mesh faces")
	if failures:
		return
	var bounds := AABB(triangles[0] - PLACEMENT, Vector3.ZERO)
	for point in triangles:
		bounds = bounds.expand(point - PLACEMENT)
	require(bounds.position.distance_to(Vector3(-2.85, -0.745, -2.30)) < EPS, "unexpected minimum " + str(bounds.position))
	require(bounds.end.distance_to(Vector3(2.85, 0, 2.30)) < EPS, "unexpected maximum " + str(bounds.end))
	var anchors := {
		"left post": Vector2(-2.2, -1.4), "right post": Vector2(2.2, -1.4),
		"stove": Vector2(-0.43, 0.23), "prep table": Vector2(1.63, 0.23),
		"jar": Vector2(2.10, -0.81), "walk": Vector2.ZERO,
	}
	for key in anchors:
		var point: Vector2 = anchors[key]
		probe(key, point.x, point.y, triangles)
	for ix in 9:
		for iz in 7:
			probe("grid", lerpf(-2.81, 2.81, ix / 8.0), lerpf(-2.26, 2.26, iz / 6.0), triangles)
	for sign_value: float in [-1, 1]:
		probe("side bevel X", sign_value * 2.845, 0, triangles, 0.061)
		probe("side bevel Z", 0, sign_value * 2.295, triangles, 0.061)
		probe("outside X", sign_value * 2.86, 0, triangles, -INF)
		probe("outside Z", 0, sign_value * 2.31, triangles, -INF)
		for z_sign: float in [-1, 1]:
			probe("cut corner", sign_value * 2.84, z_sign * 2.29, triangles, -INF)
	print("FLOOR_LOCAL ", bounds, " triangles=", triangles.size() / 3, " probes=", probes)


func inspect_asset() -> void:
	var version := Engine.get_version_info()
	require(version.major == 4 and version.minor == 7 and version.patch == 2, "expected Godot 4.7.2")
	var args := OS.get_cmdline_user_args()
	var path := args[0] if not args.is_empty() else "res://kitchen_earthen_floor.glb"
	var scene := load(path) as PackedScene
	if scene == null:
		printerr("QC_FAIL missing GLB")
		quit(1)
		return
	var model := scene.instantiate() as Node3D
	root.add_child(model)
	var floor_node := model if model.name == &"KitchenEarthenFloor" else model.find_child("KitchenEarthenFloor", true, false) as Node3D
	require(floor_node != null, "missing KitchenEarthenFloor")
	if floor_node != null:
		require(floor_node.global_transform.is_equal_approx(Transform3D.IDENTITY), "floor origin must match source")
		var body := floor_node.get_node_or_null("FloorBody") as MeshInstance3D
		require(body != null and body.mesh != null, "missing FloorBody mesh")
		if failures == 0:
			inspect_geometry(model, body)
	model.free()
	print("KITCHEN_EARTHEN_FLOOR failures=", failures)
	quit(0 if failures == 0 else 1)
