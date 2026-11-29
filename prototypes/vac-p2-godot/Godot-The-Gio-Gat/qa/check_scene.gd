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
	var growing := view.get_node("DangLon")
	var ready := view.get_node("DenGio")
	var empty := view.get_node("DaGat")
	var timer := growing.get_node("DangLon") as Sprite2D
	var rice := ready.get_node("DenGio") as Sprite2D
	verify(growing.visible and timer.visible and not growing.get_node("DenGio").visible, "growing shows hourglass only")
	verify(ready.visible and rice.visible and not ready.get_node("DangLon").visible, "ready shows sheaf only")
	verify(not empty.visible, "after harvest no tag")
	verify(timer.position == Vector2(0,-13) and rice.position == timer.position, "matching foot anchor (16,29)")
	verify(timer.texture.get_size() == Vector2(32,32) and rice.texture.get_size() == Vector2(32,32), "native 32×32 textures")
	verify(growing.texture_filter == CanvasItem.TEXTURE_FILTER_NEAREST and ready.texture_filter == growing.texture_filter, "nearest")
	for x in [null,{"marker":"ready","itemId":null},{"marker":"ready","itemId":""},{"marker":"garbage","itemId":"CROP_01"}]:
		view.apply_sample(growing,x)
		verify(not growing.visible, "invalid sample hides tag")
	verify(view.find_children("*","BaseButton",true,false).is_empty(), "no input button")
	verify(view.find_children("*","CollisionObject2D",true,false).is_empty(), "no collider")
	var dir := OS.get_environment("VAC_ART_QA_DIR")
	for name in ["dang_lon", "den_gio"]:
		var im := Image.new()
		var svg := FileAccess.get_file_as_string("res://asset/the_gio_gat_" + name + ".svg")
		verify(im.load_svg_from_string(svg) == OK and im.get_size() == Vector2i(32,32), "Godot SVG decoder " + name)
		verify(im.get_pixel(0,0).a == 0 and im.get_pixel(9,7).a == 1, "true alpha " + name)
		verify(not dir.is_empty() and im.save_png(dir.path_join(name + ".png")) == OK, "write decoder PNG " + name)
	print("Godot art + readout: %d/%d" % [count-bad,count])
	quit(0 if bad == 0 else 1)
