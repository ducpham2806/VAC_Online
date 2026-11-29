extends SceneTree

var passed := 0
var failed := 0

func _initialize() -> void:
	call_deferred("_test")

func expect(ok: bool, name: String) -> void:
	passed += int(ok)
	failed += int(not ok)
	print(("PASS " if ok else "FAIL ") + name)

func _test() -> void:
	var view := (load(ProjectSettings.get_setting("application/run/main_scene")) as PackedScene).instantiate()
	root.add_child(view)
	var pond: Node2D = view.get_node("Pond")
	var toggle: CheckButton = view.get_node("Motion")
	expect(pond.is_processing() and not pond.reduced and not toggle.button_pressed, "wave processing on first demo entry")
	expect(pond.texture_filter == CanvasItem.TEXTURE_FILTER_NEAREST and pond.scale == Vector2(3,3), "nearest with integer pixel scale")
	expect(view.find_children("*","CollisionObject2D",true,false).is_empty(), "decorative scene without collision or game nodes")
	var source := FileAccess.get_file_as_string("res://pinned/estate_features.tscn.txt")
	var reference: Array[Rect2i] = []
	var rx := RegEx.new()
	rx.compile("\\[node name=\"(Center|Edges|Corners)\" type=\"ColorRect\" parent=\"Pond/Water\"\\]\\noffset_left = (-?[0-9.]+)\\noffset_top = (-?[0-9.]+)\\noffset_right = (-?[0-9.]+)(?:\\noffset_bottom = (-?[0-9.]+))?")
	for match_: RegExMatch in rx.search_all(source):
		var l := int(float(match_.get_string(2)))
		var t := int(float(match_.get_string(3)))
		var r := int(float(match_.get_string(4)))
		var b := int(float(match_.get_string(5)))
		reference.append(Rect2i(l,t,r-l,b-t))
	expect(reference.size() == 3 and pond.RECTS == reference, "exact stock Pond/Water contour for all three rectangles")
	expect(pond.WATER == Color("#2E8B8D") and pond.GRASS.resource_path == "res://pinned/tile_grass_xuan.png", "existing spring tint and exact grass")
	expect(pond.PHASE_OFFSETS == [0,7,15], "three position-dependent phase offsets")
	var all_frames: Array = []
	var different := {}
	for frame in range(24):
		var cells: Array[Vector3i] = pond.trace(frame)
		var dedupe := {}
		var within := true
		var seen_clusters := {}
		for pixel in cells:
			var pt := Vector2i(pixel.x,pixel.y)
			var covered := false
			for rect in reference:
				covered = covered or rect.has_point(pt)
			within = within and covered and pixel.z >= 0 and pixel.z < 3 and not dedupe.has(pt)
			dedupe[pt] = true
			seen_clusters[0 if pt.x < -25 else (1 if pt.x < 25 else 2)] = true
		expect(within and seen_clusters.size() == 3, "tick %02d: three clusters, no overlap or outside pond" % frame)
		var json_cells: Array = []
		for xy in cells:
			json_cells.append([xy.x,xy.y,xy.z])
		different[JSON.stringify(json_cells)] = true
		all_frames.append(json_cells)
	expect(different.size() >= 20 and pond.trace(24) == pond.trace(0), "at least 20 distinct views and wraps exactly after two seconds")
	var motion_start: int = pond.tick
	await create_timer(.20).timeout
	expect(pond.tick != motion_start, "Godot process advances through actual scene")
	toggle.button_pressed = true
	var frozen: int = pond.tick
	var held: Array[Vector3i] = pond.trace(frozen)
	pond.advance(0.48)
	await create_timer(.27).timeout
	expect(pond.reduced and not pond.is_processing() and pond.tick == frozen and pond.trace(pond.tick) == held, "reduce motion stops updates and freezes current shape")
	toggle.button_pressed = false
	expect(not pond.reduced and pond.is_processing() and pond.tick == frozen, "resume preserves phase immediately")
	await create_timer(.20).timeout
	expect(pond.tick != frozen, "Godot process resumes naturally")
	pond.set_process(false)
	var old_tick: int = pond.tick
	pond.advance(-1.0)
	pond.advance(INF)
	expect(old_tick == pond.tick, "bad deltas cannot step frame")
	var dst := OS.get_environment("VAC_AO_JSON")
	if not dst.is_empty():
		var output := FileAccess.open(dst, FileAccess.WRITE)
		if output != null:
			output.store_string(JSON.stringify(all_frames) + "\n")
		else:
			failed += 1
	root.remove_child(view)
	view.free()
	print("RESULT %d/%d" % [passed, passed+failed])
	quit(int(failed != 0))
