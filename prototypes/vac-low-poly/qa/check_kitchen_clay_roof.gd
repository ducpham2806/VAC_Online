extends SceneTree

const EPS := 0.002
const PITCH := 0.43
const Z_CENTER := -0.01450
var failures := 0


func _initialize() -> void:
	check_asset.call_deferred()


func require(ok: bool, detail: String) -> void:
	if not ok:
		failures += 1
		printerr("QA_FAIL ", detail)


func faces_of(node: Node3D) -> PackedVector3Array:
	var meshes := node.find_children("*", "MeshInstance3D", true, false)
	if node is MeshInstance3D:
		meshes.append(node)
	var points := PackedVector3Array()
	for child in meshes:
		var part := child as MeshInstance3D
		if part.mesh == null or not part.is_visible_in_tree():
			continue
		for vertex in part.mesh.get_faces():
			var p := part.to_global(vertex)
			require(p.is_finite(), "invalid vertex")
			points.append(p)
	require(not points.is_empty(), "missing mesh: " + str(node.name))
	return points


func bounds_of(points: PackedVector3Array) -> AABB:
	var bounds := AABB(points[0], Vector3.ZERO)
	for p in points:
		bounds = bounds.expand(p)
	return bounds


func top_y(x: float, z: float, faces: PackedVector3Array) -> float:
	var y := -INF
	for i in range(0, faces.size(), 3):
		var hit: Variant = Geometry3D.ray_intersects_triangle(Vector3(x, 1, z), Vector3.DOWN, faces[i], faces[i+1], faces[i+2])
		if hit != null:
			y = maxf(y, hit.y)
	return y


func check_geometry(roof: Node3D, slab: Node3D) -> void:
	var plate := faces_of(slab)
	var entire := faces_of(roof)
	if failures:
		return
	var bounds := bounds_of(plate)
	require(bounds.size.distance_to(Vector3(4.92, 0.13, 1.36)) < EPS, "unexpected slab size")
	require(bounds.get_center().length() < EPS, "slab center must be at local origin")
	var group := roof.get_node_or_null("TileRidges") as Node3D
	require(group != null, "missing TileRidges")
	if group == null:
		return
	var ridges := faces_of(group)
	if ridges.is_empty():
		return
	for i in 11:
		var x := (i - 5) * PITCH
		var strip := PackedVector3Array()
		for point in ridges:
			if absf(point.x - x) < PITCH / 2.0:
				strip.append(point)
		require(not strip.is_empty(), "missing ridge at x=" + str(x))
		if strip.is_empty():
			continue
		var ridge := bounds_of(strip)
		require(ridge.get_center().distance_to(Vector3(x, 0.07154, Z_CENTER)) < EPS, "ridge center/pitch mismatch")
		require(absf(ridge.size.z - 1.29) < EPS, "incorrect longitudinal ridge length")
		var placement := Transform3D(Basis(Vector3.RIGHT, 0.2), Vector3(0, 2.10, -1.59))
		require((placement * ridge.get_center()).distance_to(Vector3(x, 2.173, -1.59)) < EPS, "placed ridge center mismatch")
		var shoulder := x + PITCH / 2.0
		var crest := top_y(x, Z_CENTER + 0.001, entire)
		var valley := top_y(shoulder, Z_CENTER + 0.001, entire)
		require(is_finite(crest) and is_finite(valley) and crest - valley > EPS, "no raised crest at " + str(x))
		require(absf(valley - bounds.end.y) < EPS, "valley does not meet slab top")
		print("ROOF_SECTION ", i + 1, " x=", x, " crest_y=", crest, " valley_y=", valley, " rise=", crest-valley)
	print("ROOF_LOCAL slab=", bounds, " overall=", bounds_of(entire), " triangles=", entire.size()/3)


func check_asset() -> void:
	var version := Engine.get_version_info()
	require(version.major == 4 and version.minor == 7 and version.patch == 2, "expected Godot 4.7.2")
	var args := OS.get_cmdline_user_args()
	var path := args[0] if not args.is_empty() else "res://kitchen_clay_roof.glb"
	var resource := load(path) as PackedScene
	if resource == null:
		printerr("QA_FAIL missing imported GLB")
		quit(1)
		return
	var model := resource.instantiate() as Node3D
	if model == null:
		printerr("QA_FAIL expected Node3D")
		quit(1)
		return
	root.add_child(model)
	var roof := model if model.name == &"KitchenClayRoof" else model.find_child("KitchenClayRoof", true, false) as Node3D
	require(roof != null, "missing KitchenClayRoof")
	if roof != null:
		require(roof.global_transform.is_equal_approx(Transform3D.IDENTITY), "flat root must have identity transform")
		var slab := roof.get_node_or_null("RoofSlab") as Node3D
		require(slab != null, "missing RoofSlab")
		if failures == 0:
			check_geometry(roof, slab)
	model.free()
	print("KITCHEN_CLAY_ROOF ", "PASS" if failures == 0 else "FAIL", " failures=", failures)
	quit(0 if failures == 0 else 1)
