extends SceneTree

var checks := 0
var failures := 0

func _initialize() -> void:
	call_deferred("check_entry")

func require(ok: bool, name: String) -> void:
	checks += 1
	if not ok:
		failures += 1
	print(("PASS " if ok else "FAIL ") + name)

func check_entry() -> void:
	var scene_path := ProjectSettings.get_setting("application/run/main_scene") as String
	require(scene_path == "res://Preview.tscn", "detached Godot entry point")
	var demo := (load(scene_path) as PackedScene).instantiate() as Node2D
	root.add_child(demo)
	var crops: Array = demo.get("plots")
	var buttons: Array = demo.get("buttons")
	var wet: CheckButton = demo.get("wet_button")
	require(crops.size() == 3 and buttons.size() == 4, "3 neighboring plots, 4 phase buttons")
	var ids := ["CROP_01", "CROP_06", "CROP_02"]
	var frames: Array = []
	var draft_width: Array[int] = []
	var draft_height: Array[int] = []
	for stage in range(4):
		(buttons[stage] as Button).pressed.emit()
		var selected_count := 0
		for button: Button in buttons:
			selected_count += int(button.button_pressed)
		require(selected_count == 1 and (buttons[stage] as Button).button_pressed, "stage %d only selected phase" % stage)
		for is_wet in [true, false]:
			wet.button_pressed = is_wet
			var footprints: Array[Rect2] = []
			var dims: Array = []
			for col in range(3):
				var plot: Area2D = crops[col]
				var crop := plot.get_node("Rice") as Sprite2D
				var soil := plot.get_node("WetSoil") as Sprite2D
				var expected_dir := "draft" if col == 1 else "generated"
				var expected := "res://%s/%s_%d.png" % [expected_dir, ids[col], stage]
				var label := "%d/%s/%s" % [stage, ids[col], str(is_wet)]
				require(crop.visible and crop.texture.resource_path == expected and soil.visible == is_wet and not (plot.get_node("Outline") as Node2D).visible, label + " texture and soil through original plot render")
				var img := crop.texture.get_image()
				var used := img.get_used_rect()
				var fixed_anchor := not crop.centered and crop.offset == Vector2(-16, -48) and crop.position == Vector2(0, 15)
				require(img.get_size() == Vector2i(32, 48) and fixed_anchor and crop.get_parent().get_parent().texture_filter == CanvasItem.TEXTURE_FILTER_NEAREST, label + " 32x48 and original pivot, nearest")
				var plot_cell: Rect2 = plot.call("world_area")
				var actual := crop.global_transform * Rect2(crop.offset + Vector2(used.position), Vector2(used.size))
				require(actual.has_area() and actual.position.x >= plot_cell.position.x and actual.end.x <= plot_cell.end.x, label + " opaque width stays inside column")
				footprints.append(actual)
				dims.append({"id":ids[col], "path":expected, "used":[used.position.x,used.position.y,used.size.x,used.size.y]})
				if col == 1:
					require(used.end.y == 48 and used.position.x >= 1 and used.end.x <= 31, label + " draft floor alignment and >=1 px edges")
					if is_wet:
						draft_width.append(used.size.x)
						draft_height.append(used.size.y)
					if stage == 3:
						var purple := 0
						for y in range(img.get_height()):
							for x in range(img.get_width()):
								var p := img.get_pixel(x, y)
								if p.a8 == 255 and p.r8 == 178 and p.g8 == 58 and p.b8 == 138:
									purple += 1
						require(purple == 47, label + " 47 purple harvest cue pixels preserved")
			require(not footprints[0].intersects(footprints[1]) and not footprints[1].intersects(footprints[2]), "stage %d/%s adjacent opaque bounds do not overlap" % [stage, str(is_wet)])
			frames.append({"stage":stage, "wet":is_wet, "crops":dims})
	require(draft_width == [12,20,27,30] and draft_height == [9,13,17,19], "draft silhouette grows each phase")
	var dst := OS.get_environment("VAC_FIELD_QA_JSON")
	if not dst.is_empty():
		var output := FileAccess.open(dst,FileAccess.WRITE)
		if output != null:
			output.store_string(JSON.stringify(frames, "\t") + "\n")
		else:
			failures += 1
	root.remove_child(demo)
	demo.free()
	print("RESULT %d/%d" % [checks - failures, checks])
	quit(0 if failures == 0 else 1)
