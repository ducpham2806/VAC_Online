extends "res://LowPoly.gd"

const GardenArt := preload("res://GardenArt.gd")

const NAMES := {"CROP_02": "Rau Muống", "CROP_04": "Hành Lá", "CROP_03": "Ngô Nếp", "CROP_05": "Cải Xanh"}
var switch_beds: Button
var page := 0
var plots: Array = []
var pending_job := ""
var outcome := ""

func _ready() -> void:
	super._ready()
	switch_beds = button("Luống màu", Vector2(175, 55), _next_beds)
	switch_beds.custom_minimum_size = Vector2(156, 54)
	_button_style(switch_beds, COCOA, CREAM)
	_update_controls()

func _configure_view() -> void:
	art = GardenArt.new()
	board_path = "/garden"
	action_prefix = "/garden"
	place_name = "vườn"
	yield_name = "lúa"
	board_title = "Vườn lúa"
	clock_text = "Tới mốc lúa chín"
	waiting_state = "Lúa đang lớn"
	empty_state = "Đất trống"
	marker_offset = Vector3(-0.55, 0.25, 1.44)
	cue_offset = Vector3(0.0, 0.96, 0.38)

func _schedule(row: Dictionary, now: int) -> String:
	if not row.stocked:
		return ""
	if row.mature:
		return "Lúa đã chín"
	return "Chín sau %d phút" % _minutes_to_ready(row, now)

func _next_beds() -> void:
	if busy or not board_open:
		return
	active.clear()
	page = page + 1 if page * 2 < plots.size() else 0
	if page == 0:
		plots = current.get("crops", []).duplicate()
	status.text = "Thu khi cây đã chín" if page else "Lúa trong kho: %d" % int(current.after)
	_update_controls()

func _display_rows() -> Array:
	if not board_open or page == 0:
		return super._display_rows()
	var rows := []
	for slot in 2:
		var index := (page - 1) * 2 + slot
		rows.append(plots[index] if index < plots.size() else {"unused": true, "stocked": false, "mature": false})
	return rows

func _update_controls() -> void:
	if not board_open:
		page = 0
		plots.clear()
	super._update_controls()
	if switch_beds == null:
		return
	switch_beds.visible = board_open and not plots.is_empty()
	switch_beds.disabled = busy
	switch_beds.text = "Luống màu" if page == 0 else ("Luống tiếp" if page * 2 < plots.size() else "Về ruộng lúa")
	title.text = board_title if page == 0 else "Luống màu · %d/%d" % [page, ceili(plots.size() / 2.0)]
	clock_button.text = clock_text if page == 0 else "Tới mốc kế tiếp (thử)"
	if not board_open:
		return
	var rows := _display_rows()
	for slot in 2:
		var row: Dictionary = rows[slot]
		if page == 0:
			harvest_buttons[slot].text = "Thu lúa ô %d" % (slot + 1)
			schedules[slot].text = _schedule(row, int(current.at))
			continue
		var used: bool = not row.get("unused", false)
		for control in [states[slot], schedules[slot], harvest_buttons[slot]]:
			control.visible = used
		if not used:
			continue
		var crop: String = NAMES.get(row.species, row.species)
		states[slot].text = "Ô %d  ·  %s" % [row.number, crop if row.stocked else "Đất trống"]
		schedules[slot].text = "" if not row.stocked else ("Đã chín" if row.mature else _schedule(row, int(current.at)))
		harvest_buttons[slot].text = "Thu ô %d" % row.number if row.stocked else "Đã thu"
		harvest_buttons[slot].disabled = busy or not row.mature
	if page > 0:
		clock_button.disabled = busy or not rows.any(func(row: Dictionary) -> bool: return row.stocked and not row.mature)

func _harvest(slot: int) -> void:
	if page == 0:
		super._harvest(slot)
		return
	var row: Dictionary = _display_rows()[slot]
	if not busy and row.mature:
		_work("harvest:" + row.id)

func _advance_clock() -> void:
	if page == 0:
		super._advance_clock()
	elif not busy:
		_work("clock")

func _work(job: String) -> void:
	pending_job = job
	_send("/work/run", HTTPClient.METHOD_POST, {"id": job})

func _failed() -> void:
	pending_job = ""
	board_open = false
	super._failed()

func _received(result: int, code: int, headers: PackedStringArray, body: PackedByteArray) -> void:
	if not pending_job.is_empty():
		var response: Variant = JSON.parse_string(body.get_string_from_utf8())
		if result != HTTPRequest.RESULT_SUCCESS or code != 200 or not response is Dictionary or response.get("ok") is not bool:
			_failed()
			return
		outcome = "Việc đã đổi, kiểm tra lại ô" if not response.ok else (
			"Đã tới mốc kế tiếp" if pending_job == "clock" else "Đã thu vào Kho")
		pending_job = ""
		status.text = "Đang đọc luống…"
		_send.call_deferred(board_path)
		return
	super._received(result, code, headers, body)
	if not board_open:
		return
	var crops: Array = current.get("crops", []).duplicate(true)
	if page == 0:
		plots = crops
	else:
		# Preserve positions when a harvest removes one crop from the snapshot.
		var by_id := {}
		for crop in crops:
			by_id[crop.id] = crop
		for i in plots.size():
			var previous: Dictionary = plots[i]
			if previous.id in by_id:
				plots[i] = by_id[previous.id]
			else:
				previous.stocked = false
				previous.mature = false
		status.text = outcome
	_update_controls()
