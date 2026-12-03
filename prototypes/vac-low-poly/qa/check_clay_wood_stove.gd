extends SceneTree

const EPS := 0.001
var failures := 0


func _initialize() -> void:
	run.call_deferred()


func require(condition: bool, message: String) -> void:
	if not condition:
		failures += 1
		printerr("QA_FAIL ", message)


func faces_of(group: Node3D) -> PackedVector3Array:
	var meshes := group.find_children("*", "MeshInstance3D", true, false)
	if group is MeshInstance3D:
		meshes.append(group)
	var points := PackedVector3Array()
	for node in meshes:
		var part := node as MeshInstance3D
		require(part.mesh != null and part.skin == null and part.is_visible_in_tree(), "invalid static mesh " + str(part.name))
		if part.mesh == null:
			continue
		for vertex in part.mesh.get_faces():
			var point := part.to_global(vertex)
			require(point.is_finite(), "nonfinite vertex")
			points.append(point)
	require(points.size() >= 3, "no geometry in " + str(group.name))
	return points


# Ray starts in front of the stove and faces -Z. The largest hit Z is nearest.
func front_hit(origin: Vector3, faces: PackedVector3Array) -> float:
	var z := -INF
	for i in range(0, faces.size(), 3):
		var hit: Variant = Geometry3D.ray_intersects_triangle(origin, Vector3.FORWARD, faces[i], faces[i+1], faces[i+2])
		if hit != null:
			z = maxf(z, hit.z)
	return z


func check_geometry(base: Node3D, body: Node3D, cavity: Node3D, wood: Node3D) -> void:
	var base_points := faces_of(base)
	var shell := faces_of(body)
	var interior := faces_of(cavity)
	var logs := faces_of(wood)
	if failures:
		return
	var bounds := AABB(shell[0], Vector3.ZERO)
	for points: PackedVector3Array in [base_points, shell, interior, logs]:
		for point in points:
			bounds = bounds.expand(point)
	require(bounds.has_volume() and absf(bounds.position.y) < EPS, "stove must stand on Y=0")
	print("STOVE_BOUNDS ", bounds)
	check_opening(shell, interior, logs, bounds)


func check_opening(shell: PackedVector3Array, interior: PackedVector3Array, logs: PackedVector3Array, bounds: AABB) -> void:
	# Compare the first clay surface beside the opening to the visible back wall.
	var start_z := bounds.end.z + 1.0
	var door := Vector3(0.0, 0.43, start_z)
	var side := Vector3(0.60, 0.43, start_z)
	var fuel := Vector3(-0.138, 0.314, start_z)
	var frame_z := front_hit(side, shell)
	var back_z := front_hit(door, interior)
	var obstructing_clay := front_hit(door, shell)
	var obstructing_wood := front_hit(door, logs)
	var wood_z := front_hit(fuel, logs)
	var behind_wood := front_hit(fuel, interior)
	require(is_finite(frame_z) and is_finite(back_z), "side frame and inner wall must be present")
	require(frame_z - back_z > EPS, "Firebox wall must be recessed behind clay frame")
	require(maxf(obstructing_clay, obstructing_wood) < back_z + EPS, "front opening blocked before firebox wall")
	require(is_finite(wood_z) and is_finite(behind_wood) and wood_z > maxf(front_hit(fuel, shell), behind_wood), "wood must be exposed in front of firebox")
	print("STOVE_RAYS frame_z=", frame_z, " back_z=", back_z, " recess_m=", frame_z - back_z, " wood_z=", wood_z, " behind_wood=", behind_wood)



func run() -> void:
	var version := Engine.get_version_info()
	require(version.major == 4 and version.minor == 7 and version.patch == 2, "expected Godot 4.7.2")
	var args := OS.get_cmdline_user_args()
	var path := args[0] if not args.is_empty() else "res://clay_wood_stove.glb"
	var packed := load(path) as PackedScene
	if packed == null:
		printerr("QA_FAIL GLB did not import")
		quit(1)
		return
	var model := packed.instantiate() as Node3D
	if model == null:
		printerr("QA_FAIL expected Node3D root")
		quit(1)
		return
	root.add_child(model)
	var frame := model if model.name == &"ClayWoodStove" else model.find_child("ClayWoodStove", true, false) as Node3D
	require(frame != null, "missing ClayWoodStove")
	require(model.find_children("*", "AnimationPlayer", true, false).is_empty(), "expected static asset")
	if frame != null:
		var base := frame.find_child("StoveBase", true, false) as Node3D
		require(base != null, "missing StoveBase")
		var body := frame.find_child("StoveBody", true, false) as Node3D
		var cavity := frame.find_child("Firebox", true, false) as Node3D
		var wood := frame.find_child("Firewood", true, false) as Node3D
		require(body != null, "missing StoveBody")
		require(cavity != null, "missing Firebox")
		require(wood != null, "missing Firewood")
		if failures == 0:
			check_geometry(base, body, cavity, wood)
	model.free()
	print("CLAY_WOOD_STOVE ", "PASS" if failures == 0 else "FAIL", " failures=", failures)
	quit(0 if failures == 0 else 1)
