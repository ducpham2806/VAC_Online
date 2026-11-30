extends SceneTree

var total := 0
var passed := 0

func _initialize() -> void:
	call_deferred("_run")

func check(ok: bool, claim: String) -> void:
	total += 1
	if ok:
		passed += 1
	print("%s %s" % ["PASS" if ok else "FAIL",claim])

func _run() -> void:
	var compact := OS.get_environment("VAC_FRESH_VIEW") == "compact"
	root.size = Vector2i(844,390) if compact else Vector2i(1280,720)
	var p: Control = load("res://Preview.tscn").instantiate()
	root.add_child(p)
	await process_frame
	await process_frame
	var meter: Label = p.get_node("Content/Meter")
	var status: Label = p.get_node("Content/Status")
	var stock: Label = p.get_node("Content/Buckets")
	var p1: Label = p.get_node("Content/Receipt")
	var ctx: Label = p.get_node("Content/Note")
	var title: Label = p.get_node("Content/Capacity")
	var next: Button = p.get_node("Content/Controls/Next")
	var load_again: Button = p.get_node("Content/Controls/Load")
	var other: Button = p.get_node("Content/Controls/Other")
	check(p.rows.size() == 2, "two crop lanes")
	check(Rect2(Vector2.ZERO,root.get_visible_rect().size).encloses(p.get_node("Content").get_global_rect()), "content fits viewport")
	check([next,load_again,other].all(func(n): return n.size.y >= 44 and n.focus_mode == Control.FOCUS_ALL), "controls are focusable and 44px tall")
	for idx in 2:
		var row: Dictionary = p.rows[idx]
		check(p.lane == idx and title.text == row.name, "shows selected crop")
		for step in 2:
			var snap: Dictionary = row.steps[step]
			check(p.step == step and str(snap.label) in ctx.text, "correct preview context")
			check("không đúng mùa" in meter.text, "does not imply permission to sow")
			check("có thể được chọn" in status.text, "previous season crop eligible")
			check("Kho: 0/3" in stock.text and "Chưa đủ hàng" in stock.text, "zero stock still cannot deliver")
			check("P1 giữ nguyên" in p1.text and "không chọn" in p1.text, "unchanged P1 current-season selection")
			var before := [ctx.text,meter.text,status.text,stock.text,p1.text]
			load_again.pressed.emit()
			check(before == [ctx.text,meter.text,status.text,stock.text,p1.text], "reload remains static and makes no order")
			next.pressed.emit()
		other.pressed.emit()
	print("RESULT %d/%d · %s" % [passed,total,"compact" if compact else "wide"])
	quit(0 if passed == total else 1)
