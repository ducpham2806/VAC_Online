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
	var preview := (load(ProjectSettings.get_setting("application/run/main_scene")) as PackedScene).instantiate()
	root.add_child(preview)
	var effects: Dictionary = preview.water
	var plots: Dictionary = preview.plots
	var a: Node2D = effects["A"]
	var b: Node2D = effects["B"]
	var ap: AnimationPlayer = a.get_node("Player")
	var bp: AnimationPlayer = b.get_node("Player")
	var sprite: Sprite2D = a.get_node("Drop")
	var palette_file := FileAccess.get_file_as_string("res://qa/vac_base.gpl")
	var palette := {}
	for i: String in palette_file.split("\n"):
		if i.strip_edges().begins_with("#") or not "\t#" in i:
			continue
		palette[i.split("\t#")[1].split(" ")[0].to_lower()] = true
	expect(palette.size() == 64, "exact 64-cue palette")
	expect(not a.visible and not b.visible and not ap.is_playing() and not bp.is_playing(), "inactive on entry, no autoplay")
	expect(preview.find_children("*","CollisionObject2D",true,false).is_empty(), "effect and fixture have no gameplay collisions")
	var clip: Animation = ap.get_animation(&"tuoi")
	expect(clip.loop_mode == Animation.LOOP_NONE and is_equal_approx(clip.length,10.0/12.0), "no loop, exact 10/12 duration")
	expect(sprite.hframes == 10 and sprite.texture.get_size() == Vector2(80,8) and a.texture_filter == CanvasItem.TEXTURE_FILTER_NEAREST, "10 native 8x8 cells, nearest")
	preview.miss.pressed.emit()
	preview.receive_demo("X1","C","WATER",true)
	preview.receive_demo("X2","A","HARVEST",true)
	expect(not a.visible and not b.visible and preview.accepted.is_empty(), "denied, unknown cell and wrong action ignored")
	expect(plots["A"].texture == preview.DRY and plots["B"].texture == preview.DRY, "denied requests leave both plots unchanged")
	preview.ok_a.pressed.emit()
	expect(a.visible and ap.is_playing() and not b.visible and not bp.is_playing(), "A success shows only its tile")
	expect(plots["A"].texture == preview.WET and plots["B"].texture == preview.DRY, "only target switches to official wet soil")
	var frames := []
	var rgba := sprite.texture.get_image()
	var first_five_y: Array[int] = []
	for frame in range(10):
		ap.seek(frame / 12.0 + 0.01, true)
		var source := rgba.get_region(Rect2i(frame * 8, 0, 8, 8))
		var binary_and_palette := true
		for y in range(8):
			for x in range(8):
				var pixel := source.get_pixel(x,y)
				if not (pixel.a8 == 0 or (pixel.a8 == 255 and palette.has(pixel.to_html(false)))):
					binary_and_palette = false
		expect(binary_and_palette and source.get_used_rect().has_area(), "frame %d alpha/palette occupancy" % frame)
		expect(sprite.frame == frame and a.visible, "native discrete animation frame %d" % frame)
		if frame < 5:
			first_five_y.append(int(sprite.position.y))
		frames.append({"frame":sprite.frame,"x":sprite.position.x,"y":sprite.position.y})
	expect(first_five_y == [-18,-15,-12,-9,-3], "droplet descends before scattering")
	var before := sprite.global_position
	preview.stage.position += Vector2(13,-22)
	expect(sprite.global_position - before == Vector2(13,-22), "vfx follows moving parent exactly")
	preview.receive_demo("A1", "A", "WATER", true)
	expect(sprite.frame == 9 and preview.accepted.size() == 1, "same receipt does not rewind running clip")
	preview.ok_b.pressed.emit()
	expect(a.visible and b.visible and b.frame_id == 0 and a.frame_id == 9, "different accepted plot has independent frame")
	ap.advance(0.1)
	expect(not a.visible and not ap.is_playing() and b.visible, "A hides at end without hiding B")
	bp.advance(1.0)
	expect(not b.visible and not bp.is_playing(), "B one-shot fully hides")
	preview.receive_demo("A1", "A", "WATER", true)
	expect(not a.visible and not ap.is_playing() and preview.accepted.size() == 2, "same receipt does not revive finished clip")
	preview.receive_demo("A2", "A", "WATER", true)
	expect(a.visible and a.frame_id == 0 and ap.is_playing(), "new receipt restarts from frame zero")
	ap.advance(1.0)
	expect(not a.visible, "second accepted A clip ends")
	preview.receive_demo("A3", "A", "WATER", true)
	await create_timer(0.21).timeout
	expect(a.visible and a.frame_id >= 2 and a.frame_id <= 7, "native running entry advances without seek")
	await create_timer(0.71).timeout
	expect(not a.visible and not ap.is_playing(), "native running entry ends without manual advance")
	var dst := OS.get_environment("VAC_GIOT_JSON")
	if not dst.is_empty():
		var out := FileAccess.open(dst,FileAccess.WRITE)
		if out != null:
			out.store_string(JSON.stringify(frames,"\t")+"\n")
		else:
			failed += 1
	root.remove_child(preview)
	preview.free()
	print("RESULT %d/%d" % [passed, passed+failed])
	quit(int(failed != 0))
