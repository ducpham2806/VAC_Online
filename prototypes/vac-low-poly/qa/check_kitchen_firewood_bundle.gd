extends SceneTree

var failures := 0


func _initialize() -> void:
	inspect.call_deferred()


func require(ok: bool, detail: String) -> void:
	if not ok:
		failures += 1
		printerr("QC_FAIL ", detail)


func faces_of(node: Node3D) -> PackedVector3Array:
	var parts := node.find_children("*", "MeshInstance3D", true, false)
	if node is MeshInstance3D:
		parts.append(node)
	var faces := PackedVector3Array()
	for child in parts:
		var part := child as MeshInstance3D
		if part.mesh != null:
			for vertex in part.mesh.get_faces():
				var p := part.to_global(vertex)
				require(p.is_finite(), "invalid vertex")
				faces.append(p)
	require(not faces.is_empty(), "missing triangles for " + str(node.name))
	return faces


func bounds_of(points: PackedVector3Array) -> AABB:
	var bounds := AABB(points[0], Vector3.ZERO)
	for p in points:
		bounds = bounds.expand(p)
	return bounds


# Weld equal positions across material seams before counting connected triangle sets.
func components(faces: PackedVector3Array) -> int:
	var adjacency := {}
	for i in range(0, faces.size(), 3):
		for j in 3:
			var first := faces[i + j].snappedf(0.00001)
			var second := faces[i + (j + 1) % 3].snappedf(0.00001)
			if not adjacency.has(first):
				adjacency[first] = []
			adjacency[first].append(second)
	var seen := {}
	var total := 0
	for vertex: Vector3 in adjacency:
		if seen.has(vertex):
			continue
		total += 1
		var pending: Array[Vector3] = [vertex]
		while not pending.is_empty():
			var point: Vector3 = pending.pop_back()
			if seen.has(point):
				continue
			seen[point] = true
			for neighbor: Vector3 in adjacency[point]:
				if not seen.has(neighbor):
					pending.append(neighbor)
	return total


func front_hit(x: float, y: float, wood: PackedVector3Array) -> float:
	var nearest := -INF
	for i in range(0, wood.size(), 3):
		var hit: Variant = Geometry3D.ray_intersects_triangle(Vector3(x, y, 1), Vector3.FORWARD,
				wood[i], wood[i + 1], wood[i + 2])
		if hit != null:
			nearest = maxf(nearest, hit.z)
	return nearest


func measure(bundle: Node3D, logs: Node3D, bindings: Node3D) -> void:
	var entire := faces_of(bundle)
	var wood := faces_of(logs)
	var bands := faces_of(bindings)
	if failures:
		return
	var log_count := components(wood)
	var band_count := components(bands)
	require(log_count == 5, "expected five logs, got " + str(log_count))
	require(band_count == 2, "expected two bindings, got " + str(band_count))
	print("COMPONENTS logs=", log_count, " bindings=", band_count)
	var bounds := bounds_of(entire)
	require(bounds.size.x >= 0.34 and bounds.size.x <= 0.42, "bundle width")
	require(bounds.size.y >= 0.18 and bounds.size.y <= 0.23, "bundle height")
	require(bounds.size.z >= 0.449 and bounds.size.z <= 0.481, "bundle depth")
	require(absf(bounds.position.y) < 0.001, "base must sit at local zero")
	var probes := [Vector2(-0.122, 0.044), Vector2(0, 0.044), Vector2(0.122, 0.044),
			Vector2(-0.063, 0.138), Vector2(0.063, 0.138)]
	for p: Vector2 in probes:
		var z := front_hit(p.x, p.y, wood)
		require(z > 0.20 and z <= bounds.end.z + 0.001, "missing wood end at " + str(p))
		print("LOG_END xy=", p, " z=", z)
	for direction: float in [-1, 1]:
		var ring := PackedVector3Array()
		for point in bands:
			if point.z * direction > 0:
				ring.append(point)
		require(not ring.is_empty(), "missing band at " + str(direction))
		if not ring.is_empty():
			var band := bounds_of(ring)
			require(absf(band.get_center().z - direction * 0.115) <= 0.003, "band position")
			require(band.size.z > 0 and band.size.z < 0.045, "band thickness")
			require(band.size.x >= 0.33 and band.size.y >= 0.17, "band does not surround bundle")
			print("BINDING ", band)
	print("BUNDLE_BOUNDS ", bounds, " triangles=", entire.size()/3)


func inspect() -> void:
	var version := Engine.get_version_info()
	require(version.major == 4 and version.minor == 7 and version.patch == 2, "expected Godot 4.7.2")
	var args := OS.get_cmdline_user_args()
	var path := args[0] if not args.is_empty() else "res://kitchen_firewood_bundle.glb"
	var scene := load(path) as PackedScene
	if scene == null:
		printerr("QC_FAIL missing asset")
		quit(1)
		return
	var model := scene.instantiate() as Node3D
	root.add_child(model)
	var bundle := model if model.name == &"KitchenFirewoodBundle" else model.find_child("KitchenFirewoodBundle", true, false) as Node3D
	require(bundle != null, "missing KitchenFirewoodBundle")
	if bundle != null:
		require(bundle.global_transform.is_equal_approx(Transform3D.IDENTITY), "root transform")
		var logs := bundle.get_node_or_null("Logs") as Node3D
		var bindings := bundle.get_node_or_null("Bindings") as Node3D
		require(logs != null and bindings != null, "missing Logs or Bindings")
		if failures == 0:
			measure(bundle, logs, bindings)
	model.free()
	print("KITCHEN_FIREWOOD_BUNDLE failures=", failures)
	quit(0 if failures == 0 else 1)
