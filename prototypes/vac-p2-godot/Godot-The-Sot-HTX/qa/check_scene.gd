extends SceneTree

var count := 0
var bad := 0
func _initialize() -> void:
	call_deferred("_test")

func verify(ok: bool, title: String) -> void:
	count += 1
	print(("PASS " if ok else "FAIL ") + title)
	if not ok:
		bad += 1

func _test() -> void:
	var view := (load("res://Preview.tscn") as PackedScene).instantiate()
	root.add_child(view)
	var missing := view.get_node("Missing")
	var full := view.get_node("Ready")
	var retired := view.get_node("Retired")
	var dash := missing.get_node("Missing") as Sprite2D
	var checkmark := full.get_node("Full") as Sprite2D
	verify(missing.visible and dash.visible and not missing.get_node("Full").visible, "real partial order uses dash")
	verify(full.visible and checkmark.visible and not full.get_node("Missing").visible, "real just-enough basket uses check")
	verify(not retired.visible and not retired.get_node("Missing").visible and not retired.get_node("Full").visible, "real replacement order hides old badge")
	var f: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://TrangThai.json"))
	for key in ["shortage","partial","complete","retired","empty"]:
		missing.apply_sample(f[key])
		verify(missing.visible == (key not in ["retired","empty"]) and dash.visible == (key in ["shortage","partial"]), "actual engine " + key)
	var wrong_id: Dictionary = f.complete.duplicate(true)
	wrong_id.activeId += 1
	var v: Dictionary = f.complete.duplicate(true)
	v.lines[0].onHand -= 1
	missing.apply_sample(v)
	verify(missing.visible and dash.visible,"one below required turns check into dash")
	var negative: Dictionary = f.complete.duplicate(true)
	negative.lines[0].onHand = -1
	var fraction: Dictionary = f.complete.duplicate(true)
	fraction.lines[0].required += 0.5
	var duplicate: Dictionary = f.complete.duplicate(true)
	duplicate.lines[1].itemId = duplicate.lines[0].itemId
	var four: Dictionary = f.complete.duplicate(true)
	four.lines.append({"itemId":"foo","required":1,"onHand":1})
	for x in [null,{},wrong_id,negative,fraction,duplicate,four,{"trackedId":1,"activeId":"1","lines":f.complete.lines},{"trackedId":1,"activeId":1,"lines":[]},{"trackedId":1,"activeId":1,"lines":[null]}]:
		missing.apply_sample(x)
		verify(not missing.visible and not dash.visible and not missing.get_node("Full").visible, "invalid/retired data hides both children")
	missing.apply_sample(f.complete)
	verify(missing.visible and not dash.visible and missing.get_node("Full").visible,"valid data restores view")
	verify(dash.position == Vector2(0,-13) and checkmark.position == dash.position and missing.texture_filter == CanvasItem.TEXTURE_FILTER_NEAREST, "shared pixel pivot and nearest")
	verify(dash.texture.get_size() == Vector2(32,32) and checkmark.texture.get_size() == Vector2(32,32), "native texture dimensions")
	verify(view.find_children("*","BaseButton",true,false).is_empty() and view.find_children("*","CollisionObject2D",true,false).is_empty(), "no controls or collisions")
	var dir := OS.get_environment("VAC_ART_QA_DIR")
	for name in ["thieu_hang", "du_hang"]:
		var im := Image.new()
		var svg := FileAccess.get_file_as_string("res://asset/so_htx_" + name + ".svg")
		verify(im.load_svg_from_string(svg) == OK and im.get_size() == Vector2i(32,32), "Godot SVG " + name)
		verify(im.get_pixel(0,0).a == 0 and im.get_pixel(22,19).a == 1, "transparent canvas " + name)
		verify(not dir.is_empty() and im.save_png(dir.path_join(name + ".png")) == OK, "write decoder PNG " + name)
	print("Godot art + readout: %d/%d" % [count-bad,count])
	quit(0 if bad == 0 else 1)
