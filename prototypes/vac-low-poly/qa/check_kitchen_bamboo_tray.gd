extends SceneTree

const EPS := 0.001
var failures := 0
var probes := 0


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
	probes += 1
	var height := -INF
	for i in range(0, faces.size(), 3):
		var hit: Variant = Geometry3D.ray_intersects_triangle(Vector3(x, 1, z), Vector3.DOWN,
				faces[i], faces[i + 1], faces[i + 2])
		if hit != null:
			height = maxf(height, hit.y)
	return height


func measure(model: Node3D, body: Node3D, weave: Node3D) -> void:
	var surface := triangles(model)
	var bowl := triangles(body)
	var weaving := triangles(weave)
	if failures:
		return
	var bounds := AABB(surface[0], Vector3.ZERO)
	for vertex in surface:
		bounds = bounds.expand(vertex)
	require(bounds.position.distance_to(Vector3(-0.31, 0, -0.31)) < EPS, "unexpected min " + str(bounds.position))
	require(bounds.end.distance_to(Vector3(0.31, 0.052, 0.31)) < EPS, "unexpected max " + str(bounds.end))
	var center := top(surface, 0, 0)
	require(center >= 0.013 - EPS and center <= 0.016 + EPS, "unexpected inner center " + str(center))
	for i in 8:
		var angle := TAU * i / 8.0 + 0.012
		var radial := Vector2.from_angle(angle)
		var base := top(bowl, radial.x * 0.16, radial.y * 0.16)
		var rim := top(bowl, radial.x * 0.304, radial.y * 0.304)
		var outer := top(surface, radial.x * 0.32, radial.y * 0.32)
		require(is_finite(base) and base > 0 and base < 0.02, "missing or raised inner floor at sample " + str(i))
		require(is_finite(rim) and absf(rim - 0.052) < EPS and rim > base + 0.025, "missing raised rim at sample " + str(i))
		require(outer == -INF, "geometry outside diameter at sample " + str(i))
		print("TRAY_PROFILE ", i, " base=", base, " rim=", rim)
	print("TRAY_BOUNDS ", bounds, " center_y=", center, " triangles=", surface.size()/3,
			" weave_triangles=", weaving.size()/3, " probes=", probes)


func inspect() -> void:
	var version := Engine.get_version_info()
	require(version.major == 4 and version.minor == 7 and version.patch == 2, "expected Godot 4.7.2")
	var args := OS.get_cmdline_user_args()
	var path := args[0] if not args.is_empty() else "res://kitchen_bamboo_tray.glb"
	var scene := load(path) as PackedScene
	if scene == null:
		printerr("QC_FAIL missing imported GLB")
		quit(1)
		return
	var model := scene.instantiate() as Node3D
	root.add_child(model)
	var tray := model if model.name == &"KitchenBambooTray" else model.find_child("KitchenBambooTray", true, false) as Node3D
	require(tray != null, "missing KitchenBambooTray")
	if tray != null:
		require(tray.global_transform.is_equal_approx(Transform3D.IDENTITY), "unexpected root transform")
		var body := tray.get_node_or_null("TrayBody") as Node3D
		var weave := tray.get_node_or_null("Weave") as Node3D
		require(body != null and weave != null, "missing TrayBody or Weave")
		if failures == 0:
			measure(tray, body, weave)
	model.free()
	print("KITCHEN_BAMBOO_TRAY failures=", failures)
	quit(0 if failures == 0 else 1)
