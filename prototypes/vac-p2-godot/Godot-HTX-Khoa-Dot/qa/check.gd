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
	var level := [5, 6, 9]
	check([next,replay,mode].all(func(b): return b.size.y >= 44 and b.focus_mode == Control.FOCUS_ALL),"controls accessible")
	check(next.has_focus(),"initial focus")
	for i in 3:
		await process_frame
		check(Rect2(Vector2.ZERO,root.get_visible_rect().size).encloses(content.get_global_rect()),"board fits")
		check(note.text == "Đầu Xuân · Bắc Bộ · Đợt 1 · Cấp %d" % level[i],"fixture context")
		check(("Không chọn · Chưa đủ cấp" if i == 0 else "Có thể chọn · Còn từ mùa Đông") in meter.text,"Northern gate")
		check("Không chọn · Ngoài miền Bắc Bộ" in status.text,"Central crop remains excluded")
		check("Không chọn · Đợt chưa mở" in bucket.text,"wave 2 remains excluded")
		check(receipt.text == "P1: không chọn ba loài này.","unchanged P1")
		var before := [note.text, meter.text, status.text, bucket.text, receipt.text]
		replay.pressed.emit()
		check(before == [note.text, meter.text, status.text, bucket.text, receipt.text],"replay unchanged")
		mode.pressed.emit()
		await process_frame
		var qty := "Kho 99" if i == 2 else "Kho 0"
		check(qty in meter.text and qty in status.text and qty in bucket.text,"quantity separate from eligibility")
		check("Trái mùa gieo" in meter.text and "Trái mùa gieo" in status.text and "Hợp mùa gieo" in bucket.text,"sowing season separate from eligibility")
		check(Rect2(Vector2.ZERO,root.get_visible_rect().size).encloses(content.get_global_rect()),"detail fits")
		mode.pressed.emit()
		check(before == [note.text, meter.text, status.text, bucket.text, receipt.text],"return restores board")
		next.pressed.emit()
	check("Cấp 5" in note.text,"cycles without altering fixture")
	print("RESULT %d/%d" % [passed, count])
	quit(0 if passed == count else 1)
