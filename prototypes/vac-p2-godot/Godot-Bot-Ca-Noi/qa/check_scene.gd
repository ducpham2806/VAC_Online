extends SceneTree

const WATER_COLORS := ["cdeff2","80deea","1d5f6e"]
var passed := 0
var failed := 0

func _initialize() -> void:
	call_deferred("_test")

func req(ok: bool, name: String) -> void:
	passed += int(ok)
	failed += int(not ok)
	print(("PASS " if ok else "FAIL ") + name)

func _test() -> void:
	var preview := (load(ProjectSettings.get_setting("application/run/main_scene")) as PackedScene).instantiate()
	root.add_child(preview)
	var a: Node2D = preview.left
	var b: Node2D = preview.right
	var foam: Sprite2D = b.foam
	var a_fish: Sprite2D = a.get_node("Animal")
	var b_fish: Sprite2D = b.get_node("Animal")
	req(a.motion == "SUBMERGED" and b.motion == "SUBMERGED" and not foam.visible, "idle preview starts submerged without foam")
	req(a_fish.texture == b_fish.texture and a_fish.texture.resource_path == "res://generated/AQUA_01_0.png", "same pinned fish at start")
	req(foam.texture.get_size() == Vector2(60,8) and foam.hframes == 5 and foam.texture_filter == CanvasItem.TEXTURE_FILTER_NEAREST, "five editable 12×8 nearest frames")
	req(foam.position == Vector2(a.FISH_TRAVEL * .5,a.FISH_SURFACE) and b.scale == Vector2.ONE, "anchored exactly at stock surfacing point")
	var pal := FileAccess.get_file_as_string("res://qa/vac_base.gpl").to_lower()
	var all_exact := true
	for c: String in WATER_COLORS:
		all_exact = all_exact and ("#" + c) in pal
	req(all_exact, "exact water palette entries")
	var atlas := foam.texture.get_image()
	for i in range(5):
		var frame := atlas.get_region(Rect2i(i*12,0,12,8))
		var syntax := frame.get_used_rect().has_area()
		for y in range(8):
			for x in range(12):
				var p := frame.get_pixel(x,y)
				syntax = syntax and (p.a8 == 0 or (p.a8 == 255 and p.to_html(false) in WATER_COLORS))
		req(syntax,"foam cell %d only binary alpha and palette" % i)
	preview.start.pressed.emit()
	req(a.is_processing() and b.is_processing(),"native demo button starts both scenes")
	a.set_process(false)
	b.set_process(false)
	var poses := []
	var frames := {}
	var seen_states := {}
	var same_stock := true
	var correct_scope := true
	var no_ready := true
	for i in range(42):
		a._process(.05)
		b._process(.05)
		var is_surface: bool = a.motion == "SURFACE"
		var expected := is_surface and a_fish.visible and a_fish.modulate.a > 0.01
		var frame_id := foam.frame
		var ratio := clampf(a.elapsed / a.duration,0.0,1.0)
		correct_scope = correct_scope and foam.visible == expected
		if expected:
			var designed := mini(4,floori(5*ratio))
			correct_scope = correct_scope and frame_id == designed
			frames[frame_id] = true
		seen_states[a.motion] = true
		same_stock = same_stock and a.motion == b.motion and is_equal_approx(a.elapsed,b.elapsed)
		same_stock = same_stock and a_fish.position.is_equal_approx(b_fish.position) and is_equal_approx(a_fish.rotation,b_fish.rotation)
		same_stock = same_stock and is_equal_approx(a_fish.modulate.a,b_fish.modulate.a) and a_fish.visible == b_fish.visible and a_fish.texture == b_fish.texture
		no_ready = no_ready and not a.ripe and not b.ripe
		poses.append({"state":a.motion,"progress":ratio,"elapsed":a.elapsed,"foam":(frame_id if foam.visible else -1),"x":a_fish.position.x,"y":a_fish.position.y,"angle":a_fish.rotation,"alpha":(a_fish.modulate.a if a_fish.visible else 0.0),"tex":a_fish.texture.resource_path,"step":i+1})
	req(seen_states.size()==4,"stock dive cycle reached all four states")
	req(frames.size()==5,"native loop displays all five special frames")
	req(correct_scope,"foam appears only while the native SURFACE fish is already visible")
	req(same_stock,"all 42 stock trajectory, rotation, visibility and texture samples identical")
	req(no_ready, "surfacing never indicates harvest readiness")
	preview.start.pressed.emit()
	await create_timer(.31).timeout
	req(a.motion == "SURFACE" and b.motion == "SURFACE" and foam.visible,"live Godot loop reaches surfacing through normal button")
	b.render(-1,false,false,[])
	req(not foam.visible and not b.occupied and not b.is_processing(),"removing occupancy clears effect immediately")
	var dst := OS.get_environment("VAC_FOAM_JSON")
	if not dst.is_empty():
		var out := FileAccess.open(dst,FileAccess.WRITE)
		if out != null:
			out.store_string(JSON.stringify(poses)+"\n")
		else:
			failed += 1
	root.remove_child(preview)
	preview.free()
	print("RESULT %d/%d" % [passed, passed+failed])
	quit(int(failed != 0))
