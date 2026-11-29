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
	var many := view.get_node("Many")
	var last := view.get_node("Last")
	var gone := view.get_node("Gone")
	var pair := many.get_node("Many") as Sprite2D
	var single := last.get_node("Last") as Sprite2D
	verify(many.visible and pair.visible and not many.get_node("Last").visible, "ready with more cycles uses paired eggs")
	verify(last.visible and single.visible and not last.get_node("Many").visible, "ready last cycle uses single egg")
	verify(not gone.visible and not gone.get_node("Many").visible and not gone.get_node("Last").visible, "empty after real final collection has no product icon")
	var f: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://TrangThai.json"))
	verify((view.get_node("A") as Label).text == ("Còn %d lứa" % int(f.many.cycles)), "label reports real remaining cycle count")
	verify((view.get_node("B") as Label).text == "Lứa cuối · còn 1 lứa", "label distinguishes the last cycle from yield")
	for key in ["locked","empty","growing","many","laterGrowing","last","gone","neighbor","restarted"]:
		many.apply_sample(f[key])
		var obvious: bool = key in ["many","last","neighbor"]
		verify(many.visible == obvious and pair.visible == (key in ["many","neighbor"]) and many.get_node("Last").visible == (key == "last"), "actual GP13 engine " + key)
	for updates in [{"cycles":0},{"cycles":-1},{"cycles":1.5},{"cycles":"1"},{"cycles":null},{"zone":"POND"},{"itemId":"AQUA_01"},{"coopOpen":false},{"coopOpen":1},{"ripe":"true"}]:
		var v: Dictionary = f.last.duplicate(true)
		v.merge(updates,true)
		many.apply_sample(v)
		verify(not many.visible and not pair.visible and not many.get_node("Last").visible, "invalid data hides both sprites")
	many.apply_sample(f.many)
	verify(many.visible and pair.visible and not many.get_node("Last").visible, "valid state recovers after malformed input")
	verify(pair.position == Vector2(0,-13) and single.position == pair.position and many.texture_filter == CanvasItem.TEXTURE_FILTER_NEAREST, "shared pixel pivot and nearest")
	verify(pair.texture.get_size() == Vector2(32,32) and single.texture.get_size() == Vector2(32,32), "native texture dimensions")
	verify(view.find_children("*","BaseButton",true,false).is_empty() and view.find_children("*","CollisionObject2D",true,false).is_empty(), "no input/controls/collision")
	var dir := OS.get_environment("VAC_ART_QA_DIR")
	for name in ["nhieu_lua", "lua_cuoi"]:
		var im := Image.new()
		var svg := FileAccess.get_file_as_string("res://asset/ro_trung_" + name + ".svg")
		verify(im.load_svg_from_string(svg) == OK and im.get_size() == Vector2i(32,32), "Godot SVG " + name)
		verify(im.get_pixel(0,0).a == 0 and im.get_pixel(12,22).a == 1, "transparent canvas " + name)
		verify(not dir.is_empty() and im.save_png(dir.path_join(name + ".png")) == OK, "write decoder PNG " + name)
	print("Godot art + readout: %d/%d" % [count-bad,count])
	quit(0 if bad == 0 else 1)
