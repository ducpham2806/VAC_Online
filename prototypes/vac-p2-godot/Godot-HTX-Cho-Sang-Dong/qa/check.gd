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
	root.size = Vector2i(844, 390) if OS.get_environment("VAC_GATE_VIEW") == "compact" else Vector2i(1280, 720)
	var p: Control = load("res://Preview.tscn").instantiate()
	root.add_child(p)
	await process_frame
	await process_frame
	var note: Label = p.get_node("Content/Note")
	var meter: Label = p.get_node("Content/Meter")
	var status: Label = p.get_node("Content/Status")
	var bucket: Label = p.get_node("Content/Buckets")
	var receipt: Label = p.get_node("Content/Receipt")
	var content: Control = p.get_node("Content")
	var next: Button = p.get_node("Content/Controls/Next")
	var replay: Button = p.get_node("Content/Controls/Load")
	var mode: Button = p.get_node("Content/Controls/Other")
	check([next,replay,mode].all(func(b): return b.size.y >= 44 and b.focus_mode == Control.FOCUS_ALL),"controls accessible")
	check(next.has_focus(),"initial focus")
	for i in 3:
		await process_frame
		check(Rect2(Vector2.ZERO,root.get_visible_rect().size).encloses(content.get_global_rect()),"board fits")
		check(note.text == "Mùa %s · Bắc Bộ · Đợt 1 · Cảnh thử" % ["Thu","Thu","Đông"][i],"fixture uses current season")
		check(meter.text == ["Chờ 10 phút","Chờ 1 ms","Đã tới hạn"][i],"exact boundary")
		check(status.text == ("Cải Cúc / Su Hào / Lúa" if i==2 else "Chưa lấy mẫu"),"new pool only at due")
		check(bucket.text == ("Lượt rút mẫu: 5 · Mía hết cửa mùa" if i==2 else "Lượt rút mẫu: 0 · Chưa xét vụ của mía"),"sample count and Mía")
		check(receipt.text == "Đơn giữ riêng: Mía · Không tự giao","held order unchanged")
		var before := [note.text, meter.text, status.text, bucket.text, receipt.text]
		replay.pressed.emit()
		check(before == [note.text, meter.text, status.text, bucket.text, receipt.text],"replay unchanged")
		mode.pressed.emit()
		await process_frame
		check(meter.text == ["Vừa bỏ đơn","P1 chưa lấp ô","P1 đã lấp ô"][i],"actual P1 control")
		check(status.text == "Không sinh thưởng","no reward")
		check(Rect2(Vector2.ZERO,root.get_visible_rect().size).encloses(content.get_global_rect()),"detail fits")
		mode.pressed.emit()
		check(before == [note.text, meter.text, status.text, bucket.text, receipt.text],"return restores board")
		next.pressed.emit()
	check(meter.text == "Chờ 10 phút", "cycles without changing deadline")
	print("RESULT %d/%d" % [passed, count])
	quit(0 if passed == count else 1)
