extends "./Preview.gd"

var board_path := "/board"
var deliver_path := "/deliver"
var port_setting := "VAC_P2_HTX_PORT"
var default_port := "8799"
var board_snapshot: Dictionary = {}
var delivery_buttons: Array[Button] = []
var board_button: Button
var request: Node
var board_open := false
var busy := false
var wallet := 0
var rice_stock := 0

func _ready() -> void:
	super._ready()
	current = {}
	next_button.hide()
	load_button.hide()
	switch_button.hide()
	caption.position.y = 322
	receipt_line.position.y = 351
	motion_button.position = Vector2(192, 423)
	motion_button.custom_minimum_size.y = 46
	for slot in range(3):
		var button := make_button("Giao phiếu", Vector2(30 + slot * 237, 376), _deliver.bind(slot))
		button.custom_minimum_size = Vector2(142, 46)
		delivery_buttons.append(button)
	board_button = make_button("Mở bảng HTX", Vector2(30, 423), _toggle_board)
	board_button.custom_minimum_size = Vector2(142, 46)
	var web := get_node_or_null("/root/P2Web")
	request = web.create_request() if web != null else HTTPRequest.new()
	request.timeout = 4.0
	request.request_completed.connect(_received)
	add_child(request)
	_open_board()

func _toggle_board() -> void:
	if busy:
		return
	if board_open:
		board_open = false
		current = {}
		active_slot = -1
		stamped_id = -1
		receipt_line.text = ""
		caption.text = "Đã đóng bảng HTX."
		_update_buttons()
		queue_redraw()
	else:
		_open_board()

func _open_board() -> void:
	_send(board_path)

func _deliver(slot: int) -> void:
	if busy or not board_open or current.board[slot] == null:
		return
	_send(deliver_path, {"slot": slot, "id": current.board[slot].id})

func _send(path: String, payload: Dictionary = {}) -> void:
	busy = true
	_update_buttons()
	caption.text = "Đang đọc bảng HTX…" if payload.is_empty() else "Đang giao phiếu…"
	var port := OS.get_environment(port_setting)
	var url := "http://127.0.0.1:%s%s" % [port if not port.is_empty() else default_port, path]
	var error: Error = request.request(url) if payload.is_empty() else request.request(
		url, ["Content-Type: application/json"], HTTPClient.METHOD_POST, JSON.stringify(payload))
	if error != OK:
		_failed()

func _failed() -> void:
	busy = false
	caption.text = "Chưa đọc được kết quả. Hãy mở lại bảng để kiểm tra."
	if not board_open:
		caption.text = "Chưa kết nối. Hãy chạy máy chủ P2 cục bộ rồi mở bảng HTX."
	_update_buttons()

func _received(result: int, status: int, _headers: PackedStringArray, body: PackedByteArray) -> void:
	var snapshot: Variant = JSON.parse_string(body.get_string_from_utf8())
	if result != HTTPRequest.RESULT_SUCCESS or status != 200 or not snapshot is Dictionary:
		_failed()
		return
	var rows: Variant = snapshot.get("board")
	if not rows is Array or rows.size() != delivery_buttons.size():
		_failed()
		return
	board_snapshot = snapshot
	var accepted: bool = snapshot.get("ok", false)
	var slot := int(snapshot.get("slot", -1))
	var old_order: Variant = snapshot.get("from")
	var replacement: Variant = snapshot.get("to")
	var map_to_receipt := {
		"action": snapshot.get("action", ""), "ok": accepted, "slot": slot,
		"from": old_order, "to": replacement, "gold": snapshot.get("gold", 0),
		"board": rows, "stock": snapshot.rice,
	}
	if accepted:
		_apply(map_to_receipt)
	else:
		current = map_to_receipt
		active_slot = -1
		stamped_id = -1
		receipt_line.text = ""
	wallet = int(snapshot.wallet)
	rice_stock = int(snapshot.rice)
	_show_status(snapshot, accepted)
	busy = false
	board_open = true
	_update_buttons()
	queue_redraw()

func _show_status(snapshot: Dictionary, accepted: bool) -> void:
	var stock := "Kho: %d lúa · %d rau muống · %d vàng" % [rice_stock, snapshot.greens, wallet]
	caption.text = stock if accepted or not snapshot.has("message") else str(snapshot.message).strip_edges()
	if not accepted and snapshot.has("message"):
		receipt_line.text = stock

func _update_buttons() -> void:
	board_button.disabled = busy
	board_button.text = "Đóng bảng" if board_open else "Mở bảng HTX"
	for slot in delivery_buttons.size():
		var button := delivery_buttons[slot]
		button.visible = board_open
		button.disabled = busy or current.is_empty() or current.board[slot] == null
