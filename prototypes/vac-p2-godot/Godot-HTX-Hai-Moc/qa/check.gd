extends SceneTree

var passed := 0
var total := 0

func _initialize() -> void:
	call_deferred("_run")

func check(value: bool, label: String) -> void:
	total += 1
	if value:
		passed += 1
	print(("PASS " if value else "FAIL ") + label)

func _run() -> void:
	var target := OS.get_environment("VAC_HTX_VIEW")
	if target == "wide":
		root.size = Vector2i(1280, 720)
	var board: Control = load("res://Preview.tscn").instantiate()
	root.add_child(board)
	await process_frame
	var rows: Array[Label] = board.row_labels
	var next: Button = board.next_button
	var reopen: Button = board.reopen_button
	var kept := rows[1].text
	check(rows[0].text.contains("Ngô Nếp") and kept.contains("Ngô Nếp") and rows[2].text.contains("Ngô Nếp"), "three original spring orders")
	check(board.season_text.text.contains("Xuân") and not next.disabled and not reopen.disabled, "scene is active in spring")
	next.pressed.emit()
	check(rows[0].text.contains("Còn ") and rows[2].text.contains("Ngô Nếp") and rows[1].text == kept, "first skip only changes slot 1")
	next.pressed.emit()
	check(rows[0].text != rows[2].text and rows[2].text.contains("Còn "), "both slots have separate timers")
	next.pressed.emit()
	check(rows[0].text.ends_with("Còn 1 giây") and rows[2].text.ends_with("Còn 48 giây"), "1ms before A: B still has 48 seconds")
	check(board.event_text.text.begins_with("Chưa đến hạn"), "early refresh reports rejection")
	next.pressed.emit()
	check(rows[0].text.contains("chờ làm mới") and rows[2].text.ends_with("Còn 47 giây"), "at exact A equality: only A ready")
	var saved: Array[String] = [rows[0].text, rows[1].text, rows[2].text]
	reopen.pressed.emit()
	check([rows[0].text, rows[1].text, rows[2].text] == saved and next.text == "Làm mới đơn 1", "reopen neither fills nor resets deadline")
	check(board.event_text.text.begins_with("Đã mở lại"), "reopen has no success cue")
	next.pressed.emit()
	var refilled := rows[0].text
	check(refilled.contains("#4 · Lúa") and rows[2].text.ends_with("Còn 47 giây") and rows[1].text == kept, "A refills in summer without touching B or held slot")
	check(board.season_text.text.contains("Hạ"), "board switched season based on receipt")
	next.pressed.emit()
	check(rows[2].text.ends_with("Còn 1 giây") and rows[0].text == refilled, "1ms before B: no auto refill")
	next.pressed.emit()
	check(rows[2].text.contains("chờ làm mới") and rows[0].text == refilled, "B reaches equality independently")
	reopen.pressed.emit()
	check(rows[2].text.contains("chờ làm mới") and rows[1].text == kept, "reopen at B boundary preserves held order")
	next.pressed.emit()
	check(rows[2].text.contains("#5 · Lúa") and rows[0].text == refilled and rows[1].text == kept, "B refills without replacing A or held slot")
	check(next.disabled, "no invented receipt after end of timeline")
	print("RESULT %d/%d" % [passed, total])
	quit(0 if passed == total and total == 16 else 1)
