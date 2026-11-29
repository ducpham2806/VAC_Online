extends SceneTree
var good := 0
var bad := 0

func _initialize() -> void:
	call_deferred("_test")

func req(ok: bool, name: String) -> void:
	print(("PASS " if ok else "FAIL ") + name)
	if ok:
		good += 1
	else:
		bad += 1

func _test() -> void:
	var sample: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://TrangThai.json"))
	var view := (load("res://Preview.tscn") as PackedScene).instantiate()
	root.add_child(view)
	var before := view.get_node("Before")
	var dredged := view.get_node("Dredged")
	var ordinary := view.get_node("Ordinary")
	var golden := view.get_node("Golden")
	req(sample.minLevel == 3 and not sample.live, "authoritative level metadata, preview not live")
	req(before.get_node("State").text == "Vét 0/1    ·    Bón 0/1" and not before.completed, "actual before state")
	req(dredged.get_node("State").text == "Vét 1/1    ·    Bón 0/1" and not dredged.completed,"dredge is one step, not both")
	req(ordinary.get_node("State").text == "Vét 1/1    ·    Bón 1/1" and ordinary.completed and not sample.ordinary.isGolden,"normal mud fulfills two objectives")
	req(golden.get_node("State").text == ordinary.get_node("State").text and golden.completed and sample.golden.isGolden, "golden and ordinary checklist finish equally")
	req(golden.get_node("Complete").text == "Đủ mục tiêu", "completion is explicitly objectives, not chapter unlock")
	req((view.get_node("Mode") as Label).text.contains("Không mở Chương 2"), "visible gated mode label")
	for specimen in [null,{},[null,null],[{"key":"DREDGE","done":true,"have":0,"target":1},sample.ordinary.applied[1]],
		[sample.ordinary.applied[1],sample.ordinary.applied[0]], [{"key":"DREDGE","done":true,"have":1.5,"target":1},sample.ordinary.applied[1]],
		[{"key":"DREDGE","done":true,"have":"1","target":1},sample.ordinary.applied[1]], [{"key":5,"done":true,"have":1,"target":1},sample.ordinary.applied[1]]]:
		before.apply_progress(specimen)
		req(not before.completed and before.get_node("State").text == "—","malformed input cannot mark done")
	before.apply_progress(sample.ordinary.applied)
	req(before.completed, "a valid payload restores worn or malformed preview")
	req(view.find_children("*","BaseButton",true,false).is_empty() and view.find_children("*","CollisionObject2D",true,false).is_empty(), "no claim or farming controls")
	req(view.texture_filter == CanvasItem.TEXTURE_FILTER_NEAREST, "crisp nearest pixel art")
	var output := OS.get_environment("VAC_ART_QA_DIR")
	for spec in [["vet_bun","DredgeIcon"],["bon_bun","ApplyIcon"]]:
		var im := Image.new()
		var svg := FileAccess.get_file_as_string("res://asset/"+spec[0]+".svg")
		req(im.load_svg_from_string(svg)==OK and im.get_size()==Vector2i(32,32),"actual SVG decoder "+spec[0])
		req(im.get_pixel(0,0).a==0 and im.get_used_rect().has_area(), "transparent and nonempty")
		req((view.get_node(spec[1]) as Sprite2D).texture.get_size()==Vector2(32,32),"native icon texture")
		req(not output.is_empty() and im.save_png(output.path_join(spec[0]+".png"))==OK,"decoder export")
	print("Godot Chapter II preview: %d/%d" % [good,good+bad])
	quit(0 if bad==0 and good==26 else 1)
