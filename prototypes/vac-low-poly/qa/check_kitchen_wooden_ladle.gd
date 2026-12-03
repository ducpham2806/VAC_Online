extends SceneTree

const EPS := 0.001
var failures := 0


func _initialize() -> void:
	inspect.call_deferred()


func require(ok: bool, detail: String) -> void:
	if not ok:
		failures += 1
		printerr("QC_FAIL ", detail)


func triangles(node: Node3D) -> PackedVector3Array:
	var meshes := node.find_children("*", "MeshInstance3D", true, false)
	if node is MeshInstance3D:
		meshes.append(node)
	var faces := PackedVector3Array()
	for child in meshes:
		var part := child as MeshInstance3D
		if part.mesh != null:
			for vertex in part.mesh.get_faces():
				var point := part.to_global(vertex)
				require(point.is_finite(), "nonfinite vertex")
				faces.append(point)
	require(not faces.is_empty(), "missing triangles for " + str(node.name))
	return faces


func top(faces: PackedVector3Array, x: float, z: float) -> float:
	var height := -INF
	for i in range(0, faces.size(), 3):
		var hit: Variant = Geometry3D.ray_intersects_triangle(Vector3(x, 1, z), Vector3.DOWN,
				faces[i], faces[i + 1], faces[i + 2])
		if hit != null:
			height = maxf(height, hit.y)
	return height


func underside(faces: PackedVector3Array, z: float) -> float:
	var lowest := INF
	for i in range(0, faces.size(), 3):
		var hit: Variant = Geometry3D.ray_intersects_triangle(Vector3(0, -1, z), Vector3.UP,
				faces[i], faces[i + 1], faces[i + 2])
		if hit != null:
			lowest = minf(lowest, hit.y)
	return lowest


func bounds_of(points: PackedVector3Array) -> AABB:
	var bounds := AABB(points[0], Vector3.ZERO)
	for point in points:
		bounds = bounds.expand(point)
	return bounds


func measure(model: Node3D, bowl_node: Node3D, handle_node: Node3D) -> void:
	var surface := triangles(model)
	var bowl := triangles(bowl_node)
	var handle := triangles(handle_node)
	if failures:
		return
	var bounds := bounds_of(surface)
	var cup := bounds_of(bowl)
	var stem := bounds_of(handle)
	require(bounds.size.z >= 0.30 and bounds.size.z <= 0.34, "length outside reference")
	require(cup.size.x >= 0.08 and cup.size.x <= 0.10, "bowl width outside reference")
	require(absf(bounds.position.y) < EPS, "base must sit at zero")
	var lowest := top(bowl, 0, 0)
	require(is_finite(lowest) and absf(lowest - 0.0045) < EPS, "missing or incorrect bowl floor")
	var outer_base := underside(bowl, 0)
	require(is_finite(outer_base) and absf(outer_base) < EPS and lowest - outer_base > EPS, "missing solid bowl bottom")
	for side: float in [-1, 1]:
		var rim := top(bowl, side * 0.044, 0)
		require(is_finite(rim) and rim - lowest >= 0.015 and rim - lowest <= 0.024, "rim depth")
		print("RIM x=", side * 0.044, " top=", rim, " depth=", rim - lowest)
	for offset: Vector2 in [Vector2(-0.02, 0), Vector2(0.02, 0), Vector2(0, -0.025), Vector2(0, 0.025)]:
		var inner := top(bowl, offset.x, offset.y)
		require(is_finite(inner) and inner >= lowest - EPS and inner < cup.end.y, "missing inner surface at " + str(offset))
	var contact := false
	for i in 20:
		var z := -0.055 + i * 0.001
		var bowl_top := top(bowl, 0, z)
		var handle_top := top(handle, 0, z)
		# Check the overlapping surfaces at the same X/Z, including the underside of the handle.
		if is_finite(bowl_top) and is_finite(handle_top):
			var bottom := underside(handle, z)
			if is_finite(bottom) and bottom <= bowl_top + EPS and handle_top >= bowl_top - EPS:
				contact = true
	require(contact, "handle does not meet bowl at neck")
	for z: float in [-0.08, -0.16, -0.25]:
		require(is_finite(top(handle, 0, z)), "missing handle along -Z at " + str(z))
	print("LADLE_BOUNDS ", bounds, " bowl=", cup, " handle=", stem, " center_y=", lowest,
			" contact=", contact, " triangles=", surface.size()/3)


func inspect() -> void:
	var version := Engine.get_version_info()
	require(version.major == 4 and version.minor == 7 and version.patch == 2, "expected Godot 4.7.2")
	var args := OS.get_cmdline_user_args()
	var path := args[0] if not args.is_empty() else "res://kitchen_wooden_ladle.glb"
	var scene := load(path) as PackedScene
	if scene == null:
		printerr("QC_FAIL missing imported GLB")
		quit(1)
		return
	var model := scene.instantiate() as Node3D
	root.add_child(model)
	var ladle := model if model.name == &"KitchenWoodenLadle" else model.find_child("KitchenWoodenLadle", true, false) as Node3D
	require(ladle != null, "missing KitchenWoodenLadle")
	if ladle != null:
		require(ladle.global_transform.is_equal_approx(Transform3D.IDENTITY), "unexpected root transform")
		var bowl := ladle.get_node_or_null("Bowl") as Node3D
		var handle := ladle.get_node_or_null("Handle") as Node3D
		require(bowl != null and handle != null, "missing Bowl or Handle")
		if failures == 0:
			measure(ladle, bowl, handle)
	model.free()
	print("KITCHEN_WOODEN_LADLE failures=", failures)
	quit(0 if failures == 0 else 1)
