extends SceneTree

const SCENE := "res://art/kitchen_review/KitchenAssetReview.tscn"
const ASSETS := {
	"RoofFrame": ["res://art/kitchen_roof_frame.glb", Vector3(0, 0.05, -1.4)],
	"Stove": ["res://art/clay_wood_stove.glb", Vector3(-0.43, 0.05, 0.23)],
	"PrepTable": ["res://art/kitchen_prep_table.glb", Vector3(1.63, 0.065, 0.23)],
	"Jar": ["res://art/kitchen_earthenware_jar.glb", Vector3(2.1, 0.06, -0.81)],
}
var failures := 0


func _initialize() -> void:
	run.call_deferred()


func require(ok: bool, message: String) -> void:
	if not ok:
		failures += 1
		printerr("QA_FAIL ", message)


func check_asset(asset: Node3D, entry: Array, floor_y: float, camera: Camera3D) -> void:
	var anchor: Vector3 = entry[1]
	require(asset.scene_file_path == entry[0], "%s source path mismatch" % asset.name)
	require(asset.global_transform.is_equal_approx(Transform3D(Basis.IDENTITY, anchor)), "%s anchor or orientation mismatch" % asset.name)
	var bounds := AABB()
	var total := 0
	var in_frame := true
	var screen_min := Vector2(INF, INF)
	var screen_max := Vector2(-INF, -INF)
	var viewport := camera.get_viewport().get_visible_rect()
	for node in asset.find_children("*", "MeshInstance3D", true, false):
		var part := node as MeshInstance3D
		if part.mesh == null or not part.is_visible_in_tree():
			continue
		for vertex in part.mesh.get_faces():
			var point := part.to_global(vertex)
			if not point.is_finite():
				require(false, "%s nonfinite geometry" % asset.name)
				return
			bounds = AABB(point, Vector3.ZERO) if total == 0 else bounds.expand(point)
			total += 1
			var projected := camera.unproject_position(point)
			screen_min = screen_min.min(projected)
			screen_max = screen_max.max(projected)
			in_frame = in_frame and not camera.is_position_behind(point) and viewport.has_point(projected)
	require(total > 0 and bounds.has_volume(), "%s missing visible geometry" % asset.name)
	require(absf(bounds.position.y - anchor.y) < 0.002 and bounds.position.y >= floor_y - 0.002, "%s base height mismatch" % asset.name)
	var margin := minf(minf(screen_min.x, screen_min.y), minf(viewport.end.x - screen_max.x, viewport.end.y - screen_max.y))
	require(in_frame and margin >= 12.0, "%s projected geometry lacks 12 px of clearance" % asset.name)
	print("REVIEW_ASSET ", asset.name, " triangles=", total/3, " bounds=", bounds, " floor_gap=", bounds.position.y - floor_y, " in_frame=", in_frame, " min_margin_px=", margin, " screen_min=", screen_min, " screen_max=", screen_max)


func run() -> void:
	var version := Engine.get_version_info()
	require(version.major == 4 and version.minor == 7 and version.patch == 2, "expected Godot 4.7.2")
	var packed := load(SCENE) as PackedScene
	if packed == null:
		printerr("QA_FAIL scene did not load")
		quit(1)
		return
	var scene := packed.instantiate() as Node3D
	if scene == null:
		printerr("QA_FAIL missing Node3D root")
		quit(1)
		return
	root.add_child(scene)
	require(scene.name == &"KitchenAssetReview", "unexpected scene root")
	var nodes := scene.find_children("*", "", true, false)
	nodes.append(scene)
	for node in nodes:
		require(node.get_script() == null and not (node is CollisionObject3D or node is CollisionShape3D or node is CollisionPolygon3D), "unexpected script or collision node: %s" % node.name)
	var floor_mesh := scene.get_node_or_null("Floor") as MeshInstance3D
	var camera := scene.get_viewport().get_camera_3d()
	var lights := scene.find_children("*", "Light3D", true, false)
	var lit := false
	for node in lights:
		var light := node as Light3D
		lit = lit or (light.is_visible_in_tree() and light.light_energy > 0)
	require(lit, "missing active light")
	require(camera != null and camera.projection == Camera3D.PROJECTION_ORTHOGONAL, "missing active orthographic camera")
	require(floor_mesh != null and floor_mesh.mesh != null, "missing floor geometry")
	if camera != null and floor_mesh != null and floor_mesh.mesh != null:
		var floor_bounds := floor_mesh.global_transform * floor_mesh.mesh.get_aabb()
		require(absf(floor_bounds.end.y - 0.05) < 0.002, "floor upper surface mismatch")
		for extent: Vector2i in [Vector2i(1280,720), Vector2i(844,390)]:
			root.size = extent
			await process_frame
			var viewport := camera.get_viewport().get_visible_rect().size
			require(viewport.is_equal_approx(Vector2(extent)), "logical viewport mismatch")
			print("REVIEW_VIEWPORT requested=", extent, " logical_size=", viewport)
			for key in ASSETS:
				var asset := scene.get_node_or_null(NodePath(key)) as Node3D
				require(asset != null, "missing instance " + str(key))
				if asset != null:
					check_asset(asset, ASSETS[key], floor_bounds.end.y, camera)
	scene.free()
	print("KITCHEN_ASSET_REVIEW ", "PASS" if failures == 0 else "FAIL", " failures=", failures)
	quit(0 if failures == 0 else 1)
