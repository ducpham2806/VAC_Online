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
	root.size = Vector2i(844,390) if OS.get_environment("VAC_GATE_VIEW") == "compact" else Vector2i(1280,720)
	var p: Control = load("res://Preview.tscn").instantiate()
	root.add_child(p)
	await process_frame
	await process_frame
	var meter: Label = p.get_node("Content/Meter")
	var status: Label = p.get_node("Content/Status")
	var bucket: Label = p.get_node("Content/Buckets")
	var receipt: Label = p.get_node("Content/Receipt")
	var content: Control = p.get_node("Content")
	var next: Button = p.get_node("Content/Controls/Next")
	var replay: Button = p.get_node("Content/Controls/Load")
	var swap: Button = p.get_node("Content/Controls/Other")
	check([next,replay,swap].all(func(b):return b.size.y>=44 and b.focus_mode==Control.FOCUS_ALL),"controls")
	check(next.has_focus(),"focus")
	for i in 2:
		check(meter.text == "Kho: 1 xô","starts with one bucket")
		check(status.text == "Cả hai ô lúa đã tưới","same washed start")
		next.pressed.emit()
		check(Rect2(Vector2.ZERO,root.get_visible_rect().size).encloses(content.get_global_rect()),"fits")
		check(meter.text == "Kho: 0 xô","bucket consumed")
		check(status.text == "Ô %d Hoàng Kim · Ô %d hết bùn" % [i+1,2-i],"winner only")
		check(receipt.text == "Lượt rút: 1 / 0","loser consumes no roll")
		check(bucket.text == "Báo Hoàng Kim: 1 · Đếm bón: +1","one effect and counter edge")
		var before := [meter.text,status.text,bucket.text,receipt.text]
		replay.pressed.emit()
		check(before == [meter.text,status.text,bucket.text,receipt.text],"display replay is pure")
		next.pressed.emit()
		check(bucket.text == "Báo Hoàng Kim: 0 · Đếm bón: +1","save reload not new edge")
		check(receipt.text == "Thu 6 lúa · Chưa bán","canonical 3x without sale")
		swap.pressed.emit()
	check(meter.text == "Kho: 1 xô","cycles to initial view")
	print("RESULT %d/%d" % [passed,count])
	quit(0 if passed==count else 1)
