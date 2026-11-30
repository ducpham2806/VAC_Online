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
	check([next,replay,mode].all(func(b): return b.size.y >= 44 and b.focus_mode == Control.FOCUS_ALL),"controls")
	check(next.has_focus(),"focus")
	for i in 3:
		await process_frame
		check(Rect2(Vector2.ZERO,root.get_visible_rect().size).encloses(content.get_global_rect()),"fits")
		check(note.text == "Mùa %s · Bắc Bộ · Đợt 1 · Cảnh thử" % ["Thu","Đông","Đông"][i],"season")
		check(meter.text == ["Còn 1 ms","Vừa đến hạn","Mở lại và thử lần nữa"][i],"boundary/reload")
		check(status.text == ("Ô 1: Chờ 1 ms · Ô 3: Chờ 1 ms" if i==0 else "Ô 1: Cải Cúc / Su Hào #5 · Ô 3: Lúa #6"),"slots and ids")
		check(bucket.text == "Ô mới: %d · Lượt rút mẫu: %d" % [2 if i==1 else 0,6 if i==1 else 0],"single eligible draw batch")
		check(receipt.text == "Ô 2: Mía #4 · Không đổi","held order")
		var before := [note.text,meter.text,status.text,bucket.text,receipt.text]
		replay.pressed.emit()
		check(before == [note.text,meter.text,status.text,bucket.text,receipt.text],"replay unchanged")
		mode.pressed.emit()
		await process_frame
		check(status.text == "Kho và vàng không đổi","no rewards or debits")
		check(Rect2(Vector2.ZERO,root.get_visible_rect().size).encloses(content.get_global_rect()),"detail fits")
		mode.pressed.emit()
		check(before == [note.text,meter.text,status.text,bucket.text,receipt.text],"return restores board")
		next.pressed.emit()
	check(meter.text == "Còn 1 ms","cycles without mutating fixture")
	print("RESULT %d/%d" % [passed,count])
	quit(0 if passed==count else 1)
