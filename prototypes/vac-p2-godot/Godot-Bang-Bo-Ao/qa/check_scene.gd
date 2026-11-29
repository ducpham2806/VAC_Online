extends SceneTree

var checks := 0
var problems: Array[String] = []

func _initialize() -> void:
	call_deferred("_test")

func verify(ok: bool, title: String) -> void:
	checks += 1
	print(("PASS " if ok else "FAIL ") + title)
	if not ok:
		problems.append(title)

func _test() -> void:
	var demo := (load("res://Preview.tscn") as PackedScene).instantiate()
	root.add_child(demo)
	var wait_prop := demo.get_node("Waiting")
	var ready_prop := demo.get_node("Ready")
	var a := wait_prop.get_node("Cho") as Sprite2D
	var b := ready_prop.get_node("Du") as Sprite2D
	verify(a.visible and not wait_prop.get_node("Du").visible, "default waiting scene")
	verify(b.visible and not ready_prop.get_node("Cho").visible, "ready scene")
	wait_prop.set("du_bun", true)
	verify(not a.visible and wait_prop.get_node("Du").visible, "waiting prop can switch to ready")
	wait_prop.set("du_bun", false)
	verify(a.visible and not wait_prop.get_node("Du").visible, "ready can switch back to waiting")
	verify(a.texture.get_size() == Vector2(32,32) and b.texture.get_size() == Vector2(32,32), "32×32 imported Texture2D")
	verify(wait_prop.texture_filter == CanvasItem.TEXTURE_FILTER_NEAREST and ready_prop.texture_filter == CanvasItem.TEXTURE_FILTER_NEAREST, "nearest filter inherited")
	verify(a.position == Vector2(0,-13) and b.position == a.position and a.centered and b.centered, "matching foot origin (16,29)")
	var path_out := OS.get_environment("VAC_ART_QA_DIR")
	verify(not path_out.is_empty(), "output directory supplied")
	var imgs: Array[Image] = []
	for name in ["cho","du"]:
		# Read the packaged SVG with the actual Godot SVG decoder; no editor viewport required.
		var svg := FileAccess.get_file_as_string("res://asset/bang_bo_ao_" + name + ".svg")
		var img := Image.new()
		verify(img.load_svg_from_string(svg) == OK, "Godot SVG raster " + name)
		verify(img.get_size() == Vector2i(32,32), "SVG 32×32 " + name)
		verify(img.get_pixel(0,0).a == 0.0 and img.get_pixel(10,10).a == 1.0, "true alpha " + name)
		verify(img.save_png(path_out.path_join(name + ".png")) == OK, "export decoder pixels " + name)
		imgs.append(img)
	var changed := 0
	var outside := 0
	for y in range(32):
		for x in range(32):
			if imgs[0].get_pixel(x,y) != imgs[1].get_pixel(x,y):
				changed += 1
				if not Rect2i(17,10,5,5).has_point(Vector2i(x,y)):
					outside += 1
	verify(changed > 0 and outside == 0, "status changes only the 5×5 glyph tile")
	verify(imgs[0].get_pixel(21,10).to_html(false) == "4e3424" and imgs[1].get_pixel(21,10).to_html(false) == "b8f272", "checkmark distinct from dash silhouette")
	print("Godot checks: %d/%d" % [checks - problems.size(), checks])
	demo.queue_free()
	quit(0 if problems.is_empty() else 1)
