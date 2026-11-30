extends "res://Preview.gd"

var board_path := "/coop"
var action_prefix := ""
var place_name := "chuồng"
var yield_name := "trứng"
var clock_text := "Tới mốc cả hai ô đủ lứa"
var empty_schedule := ""
var next_batch_text := "Còn %d lứa · Lứa kế sau %d phút"
var harvest_buttons: Array[Button] = []
var board_button: Button
var clock_button: Button
var schedules: Array[Label] = []
var request: Node
var board_open := false
var busy := false

func _ready() -> void:
	super._ready()
	take_button.hide()
	load_button.hide()
	switch_button.hide()
	current = {}
	status.position.y = 344
	motion_button.position = Vector2(471, 420)
	motion_button.custom_minimum_size.y = 46
	for slot in range(board_size):
		var x := 29 + slot * 352
		schedules.append(label("", Vector2(x + 15, 292), 15))
		var control := button("Thu %s ô %d" % [yield_name, slot + 1], Vector2(x, 369), _harvest.bind(slot))
		control.custom_minimum_size = Vector2(179, 46)
		harvest_buttons.append(control)
	board_button = button("Mở " + place_name, Vector2(29, 420), _toggle_board)
	board_button.custom_minimum_size = Vector2(152, 46)
	clock_button = button(clock_text, Vector2(198, 420), _advance_clock)
	clock_button.custom_minimum_size = Vector2(250, 46)
	var web := get_node_or_null("/root/P2Web")
	request = web.create_request() if web != null else HTTPRequest.new()
	request.timeout = 4.0
	request.request_completed.connect(_received)
	add_child(request)
	_send(board_path)

func _toggle_board() -> void:
	if busy:
		return
	if not board_open:
		_send(board_path)
		return
	board_open = false
	current = {}
	active.clear()
	status.text = "Đã đóng " + place_name + "."
	_update_controls()
	queue_redraw()

func _advance_clock() -> void:
	if board_open and not busy:
		_send(action_prefix + "/advance", HTTPClient.METHOD_POST)

func _harvest(slot: int) -> void:
	if board_open and not busy and current.board[slot].stocked:
		_send(action_prefix + "/harvest", HTTPClient.METHOD_POST, {"id": current.board[slot].id})

func _send(path: String, method := HTTPClient.METHOD_GET, payload: Dictionary = {}) -> void:
	busy = true
	_update_controls()
	status.text = "Đang đọc kết quả từ " + place_name + "…"
	var port := OS.get_environment("VAC_P2_EGGS_PORT")
	var url := "http://127.0.0.1:%s%s" % [port if not port.is_empty() else "8800", path]
	var error: Error = request.request(url, ["Content-Type: application/json"], method, JSON.stringify(payload) if not payload.is_empty() else "")
	if error != OK:
		_failed()

func _failed() -> void:
	busy = false
	active.clear()
	status.text = "Chưa đọc được kết quả. Hãy mở lại " + place_name + " để kiểm tra."
	_update_controls()
	queue_redraw()

func _received(result: int, status_code: int, _headers: PackedStringArray, body: PackedByteArray) -> void:
	var snapshot: Variant = JSON.parse_string(body.get_string_from_utf8())
	if result != HTTPRequest.RESULT_SUCCESS or status_code != 200 or not snapshot is Dictionary:
		_failed()
		return
	var rows: Variant = snapshot.get("board")
	if not rows is Array or rows.size() != schedules.size():
		_failed()
		return
	var is_harvest: bool = snapshot.has("results")
	var receipt: Dictionary = snapshot
	receipt.merge({"before": receipt.after, "targetIds": [], "results": []})
	_apply(receipt, not is_harvest)
	var stock := "%s trong kho: %d" % [yield_name.capitalize(), int(snapshot.after)]
	if not is_harvest:
		status.text = stock
	elif active.is_empty():
		status.text = "Chưa thu được " + yield_name + " · " + stock
	else:
		status.text = "Đã thu ô %d · %s" % [int(active.keys()[0]) + 1, stock]
	for slot in schedules.size():
		schedules[slot].text = _schedule(rows[slot], int(snapshot.at))
	busy = false
	board_open = true
	_update_controls()

func _schedule(row: Dictionary, now: int) -> String:
	if not row.stocked:
		return empty_schedule
	if row.mature:
		return "Còn %d lứa" % int(row.cycles)
	return next_batch_text % [int(row.cycles), _minutes_to_ready(row, now)]

func _minutes_to_ready(row: Dictionary, now: int) -> int:
	return maxi(1, ceili((int(row.matureAt) - now) / 60000.0))

func _update_controls() -> void:
	board_button.disabled = busy
	board_button.text = ("Đóng " if board_open else "Mở ") + place_name
	clock_button.disabled = busy or not board_open
	clock_button.visible = board_open
	for slot in harvest_buttons.size():
		harvest_buttons[slot].visible = board_open
		harvest_buttons[slot].disabled = busy or current.is_empty() or not current.board[slot].stocked
		schedules[slot].visible = board_open
