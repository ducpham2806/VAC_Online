extends SceneTree

var passed := 0
var count := 0
func _initialize() -> void:
	call_deferred("_run")

func check(ok: bool, name: String) -> void:
	count += 1
	passed += int(ok)
	print("%s %s" % ["PASS" if ok else "FAIL", name])

func _run() -> void:
	var compact := OS.get_environment("VAC_FRESH_VIEW") == "compact"
	root.size = Vector2i(844,390) if compact else Vector2i(1280,720)
	var panel: Control = load("res://Preview.tscn").instantiate()
	root.add_child(panel)
	await process_frame
	await process_frame
	var status: Label = panel.get_node("Content/Status")
	var stock: Label = panel.get_node("Content/Buckets")
	var context: Label = panel.get_node("Content/Note")
	var season: Label = panel.get_node("Content/Meter")
	var title: Label = panel.get_node("Content/Capacity")
	var p1: Label = panel.get_node("Content/Receipt")
	var next: Button = panel.get_node("Content/Controls/Next")
	var replay: Button = panel.get_node("Content/Controls/Load")
	var other: Button = panel.get_node("Content/Controls/Other")
	check(panel.rows.size() == 2, "two XP scenarios")
	check([next,replay,other].all(func(b): return b.size.y >= 44 and b.focus_mode == Control.FOCUS_ALL), "usable controls")
	for lane in 2:
		check(("Đủ XP" if lane == 0 else "Thiếu 1 XP") in title.text, "scenario is visible")
		for step in 2:
			await process_frame
			var eligible := lane == 0 and step == 1
			check(Rect2(Vector2.ZERO,root.get_visible_rect().size).encloses(panel.get_node("Content").get_global_rect()), "fits viewport")
			check(("Lv.3" if eligible else "Lv.2") in context.text, "level follows receipt")
			check(("Sau biên nhận" if step == 1 else "Trước khi giao") in context.text, "before and after distinguished")
			check(("có thể được chọn" if eligible else "chưa mở") in status.text, "read-only pool eligibility follows post-pay level")
			check("Kho: 0" in stock.text and (("Chưa đủ hàng" in stock.text) == eligible), "zero stock is not permission to ship")
			check("không đúng mùa" in season.text and "P1 giữ nguyên" in p1.text, "no sow or P1 rule change")
			var labels := [status.text,stock.text,context.text,season.text,p1.text]
			replay.pressed.emit()
			check(labels == [status.text,stock.text,context.text,season.text,p1.text], "replay no side effects")
			next.pressed.emit()
		other.pressed.emit()
	print("RESULT %d/%d" % [passed,count])
	quit(0 if passed==count else 1)
