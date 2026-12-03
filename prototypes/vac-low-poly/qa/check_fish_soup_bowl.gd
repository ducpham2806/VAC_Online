extends SceneTree

const EPS := 0.001
var errors := 0


func _initialize() -> void:
	check_asset.call_deferred()


func require(condition: bool, detail: String) -> void:
	if not condition:
		errors += 1
		printerr("QA_FAIL ", detail)


func vertices(part: Node3D) -> PackedVector3Array:
	var meshes := part.find_children("*", "MeshInstance3D", true, false)
	if part is MeshInstance3D:
		meshes.append(part)
	var points := PackedVector3Array()
	for node in meshes:
		var instance := node as MeshInstance3D
		if instance.mesh == null or not instance.is_visible_in_tree():
			continue
		for vertex in instance.mesh.get_faces():
			var point := instance.to_global(vertex)
			if not point.is_finite():
				require(false, "%s has nonfinite geometry" % part.name)
				return PackedVector3Array()
			points.append(point)
	require(points.size() >= 3, "%s has no visible triangles" % part.name)
	return points


func bounds(points: PackedVector3Array) -> AABB:
	var box := AABB(points[0], Vector3.ZERO)
	for point in points:
		box = box.expand(point)
	return box


func check_geometry(frame: Node3D) -> void:
	var parts := {}
	for label in ["Bowl", "Broth", "Greens", "Fish"]:
		var node := frame.get_node_or_null(NodePath(label)) as Node3D
		require(node != null, "missing " + label)
		if node != null:
			parts[label] = vertices(node)
	if errors > 0:
		return
	var pot := bounds(parts.Bowl)
	require(pot.has_volume() and absf(pot.position.y) < EPS, "bowl bottom must rest near Y=0")
	var rim := frame.get_node_or_null("Bowl/BowlRim") as Node3D
	require(rim != null, "missing BowlRim")
	if rim == null:
		return
	var rim_points := vertices(rim)
	if rim_points.is_empty():
		return
	var outline := PackedVector2Array()
	for point in rim_points:
		outline.append(Vector2(point.x, point.z))
	var footprint := Geometry2D.convex_hull(outline)
	require(footprint.size() >= 4, "degenerate rim footprint")
	var rim_top := bounds(rim_points).end.y
	for label in ["Broth", "Greens", "Fish"]:
		var points: PackedVector3Array = parts[label]
		var box := bounds(points)
		var inside := true
		for point in points:
			if not Geometry2D.is_point_in_polygon(Vector2(point.x, point.z), footprint):
				inside = false
				break
		require(inside, "%s extends outside rim footprint" % label)
		require(box.position.y >= pot.position.y, "%s extends below bowl" % label)
		if label == "Broth":
			require(box.end.y < rim_top, "broth reaches or exceeds rim top")
		print("SOUP_GEOMETRY ", label, " triangles=", points.size() / 3, " bounds=", box, " inside_rim=", inside)
	print("SOUP_BOWL bounds=", pot, " rim_top=", rim_top)


func check_asset() -> void:
	var v := Engine.get_version_info()
	require(v.major == 4 and v.minor == 7 and v.patch == 2, "expected Godot 4.7.2")
	var args := OS.get_cmdline_user_args()
	var scene := load(args[0] if not args.is_empty() else "res://fish_soup_bowl.glb") as PackedScene
	if scene == null:
		printerr("QA_FAIL GLB did not import")
		quit(1)
		return
	var model := scene.instantiate() as Node3D
	if model == null:
		printerr("QA_FAIL expected Node3D")
		quit(1)
		return
	root.add_child(model)
	var frame := model if model.name == &"FishSoupBowl" else model.find_child("FishSoupBowl", true, false) as Node3D
	require(frame != null, "missing FishSoupBowl root")
	require(model.find_children("*", "AnimationPlayer", true, false).is_empty(), "unexpected animation")
	if frame != null:
		check_geometry(frame)
	model.free()
	print("FISH_SOUP_BOWL ", "PASS" if errors == 0 else "FAIL", " failures=", errors)
	quit(0 if errors == 0 else 1)
