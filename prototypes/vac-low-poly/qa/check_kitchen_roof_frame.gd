extends SceneTree

const EPS := 0.002
var failures := 0


func _initialize() -> void:
	check_frame.call_deferred()


func require(condition: bool, message: String) -> void:
	if not condition:
		failures += 1
		printerr("QA_FAIL ", message)


func triangles(group: Node3D) -> PackedVector3Array:
	var nodes := group.find_children("*", "MeshInstance3D", true, false)
	if group is MeshInstance3D:
		nodes.append(group)
	var result := PackedVector3Array()
	for node in nodes:
		var part := node as MeshInstance3D
		if part.mesh == null or not part.is_visible_in_tree():
			continue
		for vertex in part.mesh.get_faces():
			var point := part.to_global(vertex)
			require(point.is_finite(), "nonfinite vertex")
			result.append(point)
	require(not result.is_empty(), "missing visible mesh: " + str(group.name))
	return result


func ray_z(x: float, y: float, faces: PackedVector3Array) -> float:
	var nearest := -INF
	for i in range(0, faces.size(), 3):
		var hit: Variant = Geometry3D.ray_intersects_triangle(Vector3(x,y,1), Vector3.FORWARD, faces[i], faces[i+1], faces[i+2])
		if hit != null:
			nearest = maxf(nearest, hit.z)
	return nearest


func check_geometry(frame: Node3D, posts: Node3D, beam: Node3D) -> void:
	var all_faces := triangles(frame)
	var legs := triangles(posts)
	var crossbar := triangles(beam)
	if failures:
		return
	var bounds := AABB(all_faces[0], Vector3.ZERO)
	for point in all_faces:
		bounds = bounds.expand(point)
	require(bounds.position.distance_to(Vector3(-2.35,0,-0.14)) < EPS and bounds.end.distance_to(Vector3(2.35,1.985,0.10)) < EPS, "unexpected frame bounds")
	for x: float in [-2.08, 0.0, 2.08]:
		for y: float in [0.04, 0.95, 1.774]:
			require(not is_finite(ray_z(x,y,all_faces)), "blocked opening at (%s,%s)" % [x,y])
	for x: float in [-2.2, 2.2]:
		var post_z := ray_z(x, 0.95, legs)
		require(is_finite(post_z), "missing post at x=%s" % x)
		print("POST_HIT x=", x, " y=.95 z=", post_z)
	var beam_z := ray_z(0.0, 1.88, crossbar)
	require(is_finite(beam_z), "missing beam above center opening")
	print("FRAME_BOUNDS ", bounds, " triangles=", all_faces.size()/3, " center_beam_z=", beam_z)


func check_frame() -> void:
	var v := Engine.get_version_info()
	require(v.major == 4 and v.minor == 7 and v.patch == 2, "expected Godot 4.7.2")
	var args := OS.get_cmdline_user_args()
	var path := args[0] if not args.is_empty() else "res://kitchen_roof_frame.glb"
	var scene := load(path) as PackedScene
	if scene == null:
		printerr("QA_FAIL GLB did not import")
		quit(1)
		return
	var model := scene.instantiate() as Node3D
	if model == null:
		printerr("QA_FAIL missing scene root")
		quit(1)
		return
	root.add_child(model)
	var frame := model if model.name == &"KitchenRoofFrame" else model.find_child("KitchenRoofFrame", true, false) as Node3D
	require(frame != null, "missing KitchenRoofFrame")
	if frame != null:
		var posts := frame.find_child("Posts", true, false) as Node3D
		var beam := frame.find_child("Crossbeam", true, false) as Node3D
		require(posts != null, "missing Posts")
		require(beam != null, "missing Crossbeam")
		if failures == 0:
			check_geometry(frame, posts, beam)
	model.free()
	print("KITCHEN_ROOF_FRAME ", "PASS" if failures == 0 else "FAIL", " failures=", failures)
	quit(0 if failures == 0 else 1)
