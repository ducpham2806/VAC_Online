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
	root.size = Vector2i(844,390) if OS.get_environment("VAC_MIA_VIEW") == "compact" else Vector2i(1280,720)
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
	check([next,replay,mode].all(func(b):return b.size.y>=44 and b.focus_mode==Control.FOCUS_ALL),"controls accessible")
	check(next.has_focus(),"initial focus")
	var seasons := ["Cuối Thu","Đầu Đông","Đầu Xuân"]
	for i in 3:
		await process_frame
		check(Rect2(Vector2.ZERO,root.get_visible_rect().size).encloses(content.get_global_rect()),"season fits")
		check(seasons[i] in note.text,"right season")
		check(("không chọn" if i==1 else "có thể chọn") in status.text,"fresh eligibility")
		check(("không chọn" if i==1 else "có thể chọn") in bucket.text,"replacement eligibility")
		check(("không đúng mùa" if i<2 else "đúng mùa") in meter.text and ("không" in meter.text)==(i<2),"sowing not the same as eligibility")
		check("P1: không có mía" in receipt.text,"P1 unchanged")
		var a := [note.text,status.text,bucket.text,meter.text,receipt.text]
		replay.pressed.emit()
		check(a==[note.text,status.text,bucket.text,meter.text,receipt.text],"replay season stable")
		next.pressed.emit()
	check("Cuối Thu" in note.text,"cycles without changing fixture")
	mode.pressed.emit()
	await process_frame
	check(Rect2(Vector2.ZERO,root.get_visible_rect().size).encloses(content.get_global_rect()),"receipt fits")
	check("Đầu Đông" in note.text and "vẫn giao được" in meter.text,"held order explicit")
	check("3 mía" in status.text and "86 vàng" in status.text and "2500 → 2586" in bucket.text,"one actual fixture receipt")
	var b := [status.text,bucket.text,receipt.text]
	replay.pressed.emit()
	replay.pressed.emit()
	check(b==[status.text,bucket.text,receipt.text],"replay does not grant gold")
	mode.pressed.emit()
	check("Cuối Thu" in note.text and "Đơn đã mở"==mode.text,"return doesn't advance season")
	print("RESULT %d/%d" % [passed,count])
	quit(0 if passed==count else 1)
