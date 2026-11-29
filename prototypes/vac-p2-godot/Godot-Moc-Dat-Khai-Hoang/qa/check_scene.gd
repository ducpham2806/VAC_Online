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
	var closed := view.get_node("DatHoang")
	var opened := view.get_node("RuongMo")
	var roots := closed.get_node("DatHoang") as Sprite2D
	var tilled := opened.get_node("RuongMo") as Sprite2D
	verify(closed.visible and roots.visible and not closed.get_node("RuongMo").visible, "locked shows bramble only")
	verify(opened.visible and tilled.visible and not opened.get_node("DatHoang").visible, "open shows furrow only")
	verify(roots.position == Vector2(0,-13) and tilled.position == roots.position, "matching foot anchor (16,29)")
	verify(roots.texture.get_size() == Vector2(32,32) and tilled.texture.get_size() == Vector2(32,32), "native 32×32 textures")
	verify(closed.texture_filter == CanvasItem.TEXTURE_FILTER_NEAREST and opened.texture_filter == closed.texture_filter, "nearest")
	for x in [null,{},{"marker":"open","plotPresent":false,"mapTile":"F"},{"marker":"open","plotPresent":true,"mapTile":"w"},{"marker":"locked","plotPresent":true,"mapTile":"w"},{"marker":"locked","plotPresent":"false","mapTile":"w"}]:
		view.apply_sample(closed,x)
		verify(not closed.visible, "unverified data hides marker")
	view.apply_sample(closed,{"marker":"locked","plotPresent":false,"mapTile":"w"})
	verify(closed.visible and roots.visible,"valid data restores marker after invalid data")
	verify(view.find_children("*","BaseButton",true,false).is_empty(), "no input button")
	verify(view.find_children("*","CollisionObject2D",true,false).is_empty(), "no collider")
	var dir := OS.get_environment("VAC_ART_QA_DIR")
	for name in ["dat_hoang", "ruong_mo"]:
		var im := Image.new()
		var svg := FileAccess.get_file_as_string("res://asset/moc_dat_" + name + ".svg")
		verify(im.load_svg_from_string(svg) == OK and im.get_size() == Vector2i(32,32), "Godot SVG decoder " + name)
		verify(im.get_pixel(0,0).a == 0 and im.get_pixel(15,9).a == 1, "true alpha " + name)
		verify(not dir.is_empty() and im.save_png(dir.path_join(name + ".png")) == OK, "write decoder PNG " + name)
	print("Godot art + readout: %d/%d" % [count-bad,count])
	quit(0 if bad == 0 else 1)
