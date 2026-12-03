extends SceneTree

const EPS := 0.002
var failures := 0


func _initialize() -> void:
	run.call_deferred()


func require(condition: bool, detail: String) -> void:
	if not condition:
		failures += 1
		printerr("QA_FAIL ", detail)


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
			require(point.is_finite(), "invalid triangle vertex")
			result.append(point)
	require(not result.is_empty(), "missing visible geometry: " + str(group.name))
	return result


func first_hit(origin: Vector3, direction: Vector3, faces: PackedVector3Array) -> float:
	var nearest := INF
	for i in range(0, faces.size(), 3):
		var hit: Variant = Geometry3D.ray_intersects_triangle(origin, direction, faces[i], faces[i+1], faces[i+2])
		if hit != null:
			nearest = minf(nearest, origin.distance_to(hit))
	return nearest


func check_table(frame: Node3D, tabletop: Node3D, legs: Node3D, braces: Node3D) -> void:
	var all_faces := triangles(frame)
	var top := triangles(tabletop)
	var feet := triangles(legs)
	var rails := triangles(braces)
	if failures:
		return
	var bounds := AABB(all_faces[0], Vector3.ZERO)
	for point in all_faces:
		bounds = bounds.expand(point)
	require(absf(bounds.position.y) < EPS, "table does not stand on Y=0")
	require(bounds.size.distance_to(Vector3(1.52, 1.055, 0.93)) < EPS, "unexpected table envelope: " + str(bounds))
	var origin := Vector3(-0.04, 2.0, 0.01)
	var surface := first_hit(origin, Vector3.DOWN, top)
	require(is_finite(surface) and absf(origin.y - surface - 1.055) < EPS, "bowl anchor is unsupported")
	require(absf(first_hit(origin, Vector3.DOWN, all_faces) - surface) < EPS, "mesh obstructs bowl anchor")
	var opening := Vector3(0.0, 0.48, bounds.end.z + 1.0)
	require(not is_finite(first_hit(opening, Vector3.FORWARD, all_faces)), "center opening between legs is blocked")
	var post_origin := Vector3(0.59, opening.y, opening.z)
	var post_depth := first_hit(post_origin, Vector3.FORWARD, feet)
	require(is_finite(post_depth), "expected front leg beside center opening")
	print("TABLE_FRONT_LEG hit_z=", post_origin.z - post_depth)
	print("TABLE_BOUNDS ", bounds, " top_hit_y=", origin.y - surface, " center_open=", not is_finite(first_hit(opening, Vector3.FORWARD, all_faces)))
	print("TABLE_TRIANGLES top=", top.size()/3, " legs=", feet.size()/3, " braces=", rails.size()/3)


func run() -> void:
	var version := Engine.get_version_info()
	require(version.major == 4 and version.minor == 7 and version.patch == 2, "expected Godot 4.7.2")
	var args := OS.get_cmdline_user_args()
	var path := args[0] if not args.is_empty() else "res://kitchen_prep_table.glb"
	var scene := load(path) as PackedScene
	if scene == null:
		printerr("QA_FAIL GLB did not import")
		quit(1)
		return
	var model := scene.instantiate() as Node3D
	if model == null:
		printerr("QA_FAIL expected a Node3D")
		quit(1)
		return
	root.add_child(model)
	var frame := model if model.name == &"KitchenPrepTable" else model.find_child("KitchenPrepTable", true, false) as Node3D
	require(frame != null, "missing KitchenPrepTable")
	if frame != null:
		var tabletop := frame.find_child("Tabletop", true, false) as Node3D
		var legs := frame.find_child("Legs", true, false) as Node3D
		var braces := frame.find_child("Braces", true, false) as Node3D
		require(tabletop != null, "missing Tabletop")
		require(legs != null, "missing Legs")
		require(braces != null, "missing Braces")
		if failures == 0:
			check_table(frame, tabletop, legs, braces)
	model.free()
	print("KITCHEN_PREP_TABLE ", "PASS" if failures == 0 else "FAIL", " failures=", failures)
	quit(0 if failures == 0 else 1)
