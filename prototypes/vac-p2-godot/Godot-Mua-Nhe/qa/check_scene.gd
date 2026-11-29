extends SceneTree
var passed := 0
var failed := 0

func _initialize() -> void:
	call_deferred("_test")

func req(ok: bool, text: String) -> void:
	print(("PASS " if ok else "FAIL ") + text)
	if ok:
		passed += 1
	else:
		failed += 1

func _test() -> void:
	var view := (load("res://Preview.tscn") as PackedScene).instantiate()
	root.add_child(view)
	var rain := view.get_node("On/Mua")
	var toggle := view.get_node("Toggle") as Button
	req(rain.enabled and rain.visible and rain.is_processing(), "actual preview active")
	req(rain.texture_filter == CanvasItem.TEXTURE_FILTER_NEAREST, "nearest pixels")
	req(rain.DROP.get_size()==Vector2(2,12),"native SVG size 2×12")
	req(view.get_node("Off").get_child_count()==0,"same demo base without rain")
	req(view.get_node("Off").SOIL.resource_path=="res://pinned/tile_tilled_wet.png"
		and view.get_node("On").GRASS.resource_path=="res://pinned/tile_grass_xuan.png", "actual authentic tile resources")
	req(view.find_children("*","CollisionObject2D",true,false).is_empty(), "no collider or weather actuator")
	rain.set_process(false)
	var start: Array[Vector2] = []
	for i in range(rain.POOL):
		start.append(rain.drop_at(i))
	req(start.size()==18 and start[0].x==int(start[0].x) and start[0].y==int(start[0].y), "18 integer positions")
	rain.advance(rain.STEP*0.5)
	req(rain.phase==0, "substep does not skip")
	rain.advance(rain.STEP*0.5)
	req(rain.phase==1, "fractional time advances one")
	req(rain.drop_at(0).x==start[0].x and rain.drop_at(0).y>start[0].y, "integer downward movement")
	rain.advance(-1.0)
	rain.advance(NAN)
	req(rain.phase==1,"ignores malformed deltas")
	toggle.pressed.emit()
	req(not rain.enabled and not rain.visible and not rain.is_processing(), "real toggle hides and disables processing")
	rain.advance(rain.STEP*8)
	req(rain.phase==1, "disabled clock freezes even if called")
	var held: Vector2=rain.drop_at(0)
	await create_timer(0.12).timeout
	req(rain.phase==1 and rain.drop_at(0)==held,"actual frames while off do not advance")
	toggle.pressed.emit()
	req(rain.enabled and rain.visible and rain.phase==1,"toggle resumes without jump")
	await create_timer(0.12).timeout
	req(rain.phase>1,"native process advances after enable")
	rain.set_process(false)
	rain.advance(rain.STEP*(24-rain.phase))
	req(rain.phase==0 and rain.drop_at(0)==start[0],"full phase loop")
	rain.advance(2000.0)
	req(rain.phase==0,"large exact cycling delta does not accumulate catch-up")
	var frame_dump:Array = []
	for frame in range(24):
		var drops:= []
		for i in range(rain.POOL):
			var at: Vector2=rain.drop_at(i)
			drops.append([int(at.x),int(at.y)])
		frame_dump.append(drops)
		rain.advance(rain.STEP)
	req(frame_dump.front()!=frame_dump[12] and rain.phase==0,"two distinct halves, 24-step seamless return")
	req(frame_dump.all(func(drops: Array): return drops.all(func(pt: Array): return pt[0]>=0 and pt[1]>=0 and pt[0]+2<=160 and pt[1]+12<=96)),"all drops stay within visible texture area")
	var svg := FileAccess.get_file_as_string("res://asset/mua_nhe_2x12.svg")
	var im := Image.new()
	req(im.load_svg_from_string(svg)==OK and im.get_size()==Vector2i(2,12),"Godot SVG decoder")
	req(im.get_pixel(0,0).a==0.0 and im.get_pixel(1,3).a==1.0,"true alpha and colored bead")
	var dir:=OS.get_environment("VAC_ART_QA_DIR")
	req(not dir.is_empty() and im.save_png(dir.path_join("mua_nhe.png"))==OK,"export decoded art")
	var file := FileAccess.open(dir.path_join("frames.json"),FileAccess.WRITE)
	req(file!=null,"export actual coordinate cycle")
	if file!=null:
		file.store_string(JSON.stringify({"opacity":rain.ALPHA,"frames":frame_dump}))
		file.close()
	print("Godot AR-31 rain: %d/%d" % [passed,passed+failed])
	quit(0 if passed==24 and failed==0 else 1)
