extends SceneTree
## Start the estate fixture dispatcher and run this against the staged project.
## Signals exercise the real WorkBoard handler and HTTP, not pointer hit testing.

const BOARD := preload("./WorkBoard.tscn")
var checks := 0
var failures := 0

func _initialize() -> void:
	_run.call_deferred()

func _check(ok: bool, label: String) -> bool:
	checks += 1
	if not ok:
		failures += 1
		push_error(label)
	return ok

func _idle(board: CanvasLayer) -> bool:
	var until := Time.get_ticks_msec() + 5000
	while board.busy and Time.get_ticks_msec() < until:
		await process_frame
	return not board.busy and not board.snapshot.is_empty()

func _select(board: CanvasLayer, id: String) -> bool:
	for group in board.snapshot.groups.size():
		var jobs: Array = board.snapshot.groups[group].jobs
		for index in jobs.size():
			if jobs[index].id == id:
				board.group_select.select(group)
				board.group_select.item_selected.emit(group)
				board.job_select.select(index)
				board.job_select.item_selected.emit(index)
				return true
	return false

func _preview(board: CanvasLayer, id: String, before: Dictionary) -> bool:
	board.run.pressed.emit()
	var pending: bool = board.pending_confirm == id and board.run.text == "Xác nhận"
	_check(board.snapshot == before, "Preview leaves the work-board snapshot unchanged: " + id)
	return _check(pending and not board.busy, "Preview waits without sending: " + id)

func _case(board: CanvasLayer, id: String, other: String, gold: int, stamina: int, stone: int, fields: int, reclaimed: int) -> void:
	if not _check(_select(board, id), "Offers " + id):
		return
	_check(board.detail.visible and "Chi phí" in board.detail.text, "Cost visible before press: " + id)
	if id.begins_with("repair:"):
		_check(("%d vàng" % gold) in board.detail.text and ("%d Đá" % stone) in board.detail.text,
			"Repair preview shows the gold and stone units as text")
	var before: Dictionary = board.snapshot.duplicate(true)
	if not _preview(board, id, before):
		await _idle(board)
		return
	if not _check(_select(board, other), "Can switch to " + other):
		return
	_check(board.pending_confirm.is_empty() and board.run.text == "Thực hiện", "Switch clears pending confirmation")
	if not _check(_select(board, id), "Can reselect " + id) or not _preview(board, id, before):
		return
	board.run.pressed.emit()
	_check(board.busy and board.run.disabled and board.job_select.disabled, "In-flight submission locks controls: " + id)
	if not _check(await _idle(board), "HTTP response completes: " + id):
		return
	_check(board.last_ok and board.pending_confirm.is_empty(), "Confirmed success clears pending: " + id)
	_check(int(before.gold) - int(board.snapshot.gold) == gold and int(before.stone) - int(board.snapshot.stone) == stone
		and int(before.stamina) - int(board.snapshot.stamina) == stamina and int(before.wood) == int(board.snapshot.wood),
		"Exact resource changes: " + id)
	_check(int(board.snapshot.fields) - int(before.fields) == fields and int(board.snapshot.reclaimed) - int(before.reclaimed) == reclaimed
		and not _select(board, id), "Exact land change; completed job removed: " + id)

func _run() -> void:
	var board := BOARD.instantiate() as CanvasLayer
	root.add_child(board)
	if _check(await _idle(board), "Reads the real estate fixture from loopback"):
		if _check(_select(board, "repair:KITCHEN"), "Offers kitchen repair"):
			_check("vàng" in board.detail.text and "Gỗ" in board.detail.text and "Đá" in board.detail.text
				and "🪙" not in board.detail.text and "🪵" not in board.detail.text and "🪨" not in board.detail.text,
				"Kitchen costs keep all three units without emoji")
		await _case(board, "repair:WELL", "reclaim:0", 300, 0, 4, 0, 0)
		_check(board.feedback.text.begins_with("Đã sửa Giếng"), "Repair result has no leading hammer")
		await _case(board, "reclaim:0", "repair:HOUSE", 500, 5, 0, 8, 1)
	board.queue_free()
	print("WORK_CONFIRMATION_SIGNAL %d/%d" % [checks - failures, checks])
	quit(1 if failures > 0 else 0)
