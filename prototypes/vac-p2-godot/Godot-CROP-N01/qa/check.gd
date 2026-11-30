extends SceneTree
var passed := 0
var count := 0
func _initialize() -> void:
	call_deferred("_run")
func check(ok: bool, name: String) -> void:
	count += 1
	passed += int(ok)
	print("%s %s" % ["PASS" if ok else "FAIL",name])
func _run() -> void:
	root.size=Vector2i(844,390) if OS.get_environment("VAC_GATE_VIEW")=="compact" else Vector2i(1280,720)
	var p: Control = load("res://Preview.tscn").instantiate()
	root.add_child(p)
	await process_frame
	await process_frame
	var area: Control = p.get_node("Content")
	var crop: TextureRect = p.get_node("Content/Crop")
	var next: Button = p.get_node("Content/Controls/Next")
	var replay: Button = p.get_node("Content/Controls/Load")
	var reset: Button = p.get_node("Content/Controls/Other")
	var status: Label = p.get_node("Content/Status")
	check([next,replay,reset].all(func(b):return b.size.y >= 44 and b.focus_mode==Control.FOCUS_ALL),"44px focusable buttons")
	check(next.has_focus(),"next focused")
	check(crop.texture_filter==CanvasItem.TEXTURE_FILTER_NEAREST,"nearest sprites")
	var last := 0
	for i in 4:
		await process_frame
		check(Rect2(Vector2.ZERO,root.get_visible_rect().size).encloses(area.get_global_rect()),"board fits")
		check(crop.texture != null and crop.texture.get_size() == Vector2(48,48),"actual imported image size")
		check(crop.texture.resource_path.ends_with("CROP_N01_%d.png" % i),"stage texture path")
		var im := crop.texture.get_image()
		var visible := 0
		var lavender := 0
		for y in 48:
			for x in 48:
				var px := im.get_pixel(x,y)
				if px.a > 0.99:
					visible+=1
					if px.r8>px.g8+16 and px.b8>px.g8+16:
						lavender+=1
		check(visible>last and im.get_used_rect().end.y==48,"growth and common floor")
		check(lavender>=5 if i==3 else lavender<5,"mature lavender bulb only")
		last=visible
		check(p.ready_to_harvest==(i==3),"mature uses distinct readout")
		var before := [crop.texture.resource_path,status.text]
		replay.pressed.emit()
		check(before==[crop.texture.resource_path,status.text],"repaint does not advance")
		next.pressed.emit()
	check(crop.texture.resource_path.ends_with("CROP_N01_0.png"),"cycle back to seedling")
	next.pressed.emit()
	reset.pressed.emit()
	check(crop.texture.resource_path.ends_with("CROP_N01_0.png") and not p.ready_to_harvest,"reset cannot grant maturity")
	print("RESULT %d/%d" % [passed,count])
	quit(0 if passed==count else 1)
