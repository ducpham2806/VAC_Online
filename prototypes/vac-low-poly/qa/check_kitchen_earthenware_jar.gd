extends SceneTree

const EPS := 0.002
var failures := 0


func _initialize() -> void:
	check_jar.call_deferred()


func require(condition: bool, detail: String) -> void:
	if not condition:
		failures += 1
		printerr("QA_FAIL ", detail)


func faces_of(group: Node3D) -> PackedVector3Array:
	var nodes := group.find_children("*", "MeshInstance3D", true, false)
	if group is MeshInstance3D:
		nodes.append(group)
	var faces := PackedVector3Array()
	for node in nodes:
		var part := node as MeshInstance3D
		if part.mesh == null or not part.is_visible_in_tree():
			continue
		for vertex in part.mesh.get_faces():
			var point := part.to_global(vertex)
			require(point.is_finite(), "nonfinite mesh vertex")
			faces.append(point)
	require(not faces.is_empty(), "missing geometry: " + str(group.name))
	return faces


func top_hit(x: float, z: float, faces: PackedVector3Array) -> float:
	var y := -INF
	for i in range(0, faces.size(), 3):
		var point: Variant = Geometry3D.ray_intersects_triangle(Vector3(x, 1, z), Vector3.DOWN, faces[i], faces[i+1], faces[i+2])
		if point != null:
			y = maxf(point.y, y)
	return y


func check_meshes(frame: Node3D, body: Node3D, interior: Node3D) -> void:
	var all_faces := faces_of(frame)
	var shell := faces_of(body)
	var cavity := faces_of(interior)
	if failures:
		return
	var bounds := AABB(all_faces[0], Vector3.ZERO)
	for vertex in all_faces:
		bounds = bounds.expand(vertex)
	require(absf(bounds.position.y) <= EPS, "jar base is not at Y=0")
	require(bounds.size.distance_to(Vector3(0.49, 0.58, 0.47)) <= EPS, "unexpected envelope: " + str(bounds.size))
	var rim_y := top_hit(0.218, 0.0, shell)
	require(is_finite(rim_y) and absf(rim_y - bounds.end.y) < EPS, "ray at x=.218 did not touch upper rim")
	for probe: Vector2 in [Vector2.ZERO, Vector2(0.10, 0.0), Vector2(0.0, 0.10), Vector2(-0.08, -0.07)]:
		var floor_y := top_hit(probe.x, probe.y, cavity)
		var first_y := top_hit(probe.x, probe.y, all_faces)
		require(is_finite(floor_y) and absf(first_y - floor_y) < EPS, "opening blocked or no floor at " + str(probe))
		require(absf(floor_y - 0.064) < EPS and rim_y - floor_y > EPS, "unexpected interior depth at " + str(probe))
		print("JAR_RAY xz=", probe, " first_y=", first_y, " floor_y=", floor_y, " rim_y=", rim_y, " depth=", rim_y - floor_y)
	print("JAR_GEOMETRY bounds=", bounds, " triangles=", all_faces.size()/3)



func check_jar() -> void:
	var v := Engine.get_version_info()
	require(v.major == 4 and v.minor == 7 and v.patch == 2, "expected Godot 4.7.2")
	var args := OS.get_cmdline_user_args()
	var path := args[0] if not args.is_empty() else "res://kitchen_earthenware_jar.glb"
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
	var frame := model if model.name == &"KitchenEarthenwareJar" else model.find_child("KitchenEarthenwareJar", true, false) as Node3D
	require(frame != null, "missing KitchenEarthenwareJar")
	if frame != null:
		var body := frame.find_child("JarBody", true, false) as Node3D
		var interior := frame.find_child("JarInterior", true, false) as Node3D
		require(body != null, "missing JarBody")
		require(interior != null, "missing JarInterior")
		if failures == 0:
			check_meshes(frame, body, interior)
	model.free()
	print("KITCHEN_EARTHENWARE_JAR ", "PASS" if failures == 0 else "FAIL", " failures=", failures)
	quit(0 if failures == 0 else 1)
