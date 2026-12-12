extends CanvasLayer

signal dismissed

const INK := Color("#513321")
const PAPER := Color("#fff0d1")
const GOODS := {
	"rice": "Lúa", "fish": "Cá Rô Đồng",
	"greens": "Rau Muống", "eggs": "Trứng Gà Ri",
	"corn": "Ngô Nếp", "cookedRice": "Cơm Trắng",
	"onion": "Hành Lá", "soup": "Canh Cải Cá Rô",
	"mustard": "Cải Xanh", "wallet": "Vàng",
}
var request: Node
var values: Dictionary[String, Label] = {}
var close_button: Button
var eat_button: Button
var stamina_label: Label
var eating := false
var last_eat: Dictionary = {}
var retry_button: Button
var status: Label
var snapshot: Dictionary = {}
var busy := false

func _ready() -> void:
	var blocker := ColorRect.new()
	blocker.color = Color(0.20, 0.13, 0.08, 0.60)
	add_child(blocker)
	blocker.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var center := CenterContainer.new()
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	blocker.add_child(center)
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var panel := PanelContainer.new()
	panel.custom_minimum_size.x = 536.0
	panel.add_theme_stylebox_override("panel", _fill(PAPER, 16, 18))
	center.add_child(panel)
	var sheet := VBoxContainer.new()
	sheet.add_theme_constant_override("separation", 5)
	panel.add_child(sheet)
	var header := HBoxContainer.new()
	sheet.add_child(header)
	var title := _label("Kho nông trại", 23)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	header.add_child(title)
	stamina_label = _label("Thể lực: —", 16)
	header.add_child(stamina_label)
	sheet.add_child(HSeparator.new())
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 32)
	grid.add_theme_constant_override("v_separation", 6)
	sheet.add_child(grid)
	for key in GOODS:
		var row := HBoxContainer.new()
		row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		grid.add_child(row)
		var name_label := _label(GOODS[key], 17)
		name_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(name_label)
		values[key] = _label("—", 18)
		values[key].add_theme_color_override("font_color", Color("#326140"))
		row.add_child(values[key])
	status = _label("", 14)
	status.custom_minimum_size.y = 22
	status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	sheet.add_child(status)
	var actions := HBoxContainer.new()
	actions.alignment = BoxContainer.ALIGNMENT_END
	actions.add_theme_constant_override("separation", 8)
	eat_button = _button("Ăn Cơm Trắng", _eat)
	actions.add_child(eat_button)
	sheet.add_child(actions)
	retry_button = _button("Thử lại", _load)
	actions.add_child(retry_button)
	retry_button.hide()
	close_button = _button("Đóng kho", func() -> void: dismissed.emit())
	actions.add_child(close_button)
	close_button.grab_focus()
	var web := get_node_or_null("/root/P2Web")
	request = web.create_request() if web != null else HTTPRequest.new()
	request.timeout = 4.0
	request.request_completed.connect(_receive)
	add_child(request)
	_load()

func _label(caption: String, size_px: int) -> Label:
	var label := Label.new()
	label.text = caption
	label.add_theme_color_override("font_color", INK)
	label.add_theme_font_size_override("font_size", size_px)
	return label

func _fill(color: Color, radius: int, padding: int) -> StyleBoxFlat:
	var fill := StyleBoxFlat.new()
	fill.bg_color = color
	fill.set_corner_radius_all(radius)
	for side in [SIDE_LEFT, SIDE_RIGHT, SIDE_TOP, SIDE_BOTTOM]:
		fill.set_content_margin(side, padding)
	return fill

func _button(caption: String, action: Callable) -> Button:
	var control := Button.new()
	control.text = caption
	control.custom_minimum_size.y = 46
	var wood := Color("#794a32")
	control.add_theme_stylebox_override("normal", _fill(wood, 9, 12))
	control.add_theme_stylebox_override("hover", _fill(wood.lightened(0.12), 9, 12))
	control.add_theme_stylebox_override("pressed", _fill(wood.darkened(0.12), 9, 12))
	control.add_theme_stylebox_override("disabled", _fill(Color("#d8c4a1"), 9, 12))
	control.add_theme_color_override("font_disabled_color", Color("#6a5241"))
	control.pressed.connect(action)
	return control

func _load() -> void:
	_send("")

func _eat() -> void:
	if not busy and int(snapshot.get("cookedRice", 0)) > 0:
		_send("/eat", HTTPClient.METHOD_POST)

func _send(path: String, method := HTTPClient.METHOD_GET) -> void:
	if busy:
		return
	busy = true
	eating = method == HTTPClient.METHOD_POST
	last_eat.clear()
	retry_button.hide()
	status.text = "Đang ăn…" if eating else "Đang đọc kho…"
	_update_controls()
	var port := OS.get_environment("VAC_P2_EGGS_PORT")
	var url := "http://127.0.0.1:%s/inventory%s" % [port if not port.is_empty() else "8800", path]
	if request.request(url, [], method) != OK:
		_failed()

func _receive(result: int, http_status: int, _headers: PackedStringArray, body: PackedByteArray) -> void:
	if result != HTTPRequest.RESULT_SUCCESS or http_status != 200:
		_failed()
		return
	var decoded := JSON.new()
	if decoded.parse(body.get_string_from_utf8()) != OK or not decoded.data is Dictionary:
		_failed()
		return
	var data: Dictionary = decoded.data
	var counts := {}
	for key in GOODS.keys() + ["stamina", "maxStamina"]:
		var amount: Variant = data.get(key)
		if not (amount is int or amount is float) or amount < 0 or amount != floorf(amount):
			_failed()
			return
		counts[key] = int(amount)
	var gained: Variant = data.get("gained")
	if eating and (data.get("ok") is not bool or not (gained is int or gained is float) or data.get("message") is not String):
		_failed()
		return
	status.text = ""
	if eating:
		last_eat = {"ok": data.ok, "gained": int(gained)}
		status.text = "Đã ăn Cơm Trắng · +%d thể lực" % int(gained) if data.ok else data.message
	snapshot = counts
	busy = false
	eating = false
	_update_controls()

func _update_controls() -> void:
	eat_button.disabled = busy or int(snapshot.get("cookedRice", 0)) < 1
	close_button.disabled = eating
	for key in GOODS:
		values[key].text = str(snapshot.get(key, "—"))
	stamina_label.text = "Thể lực: —" if snapshot.is_empty() else "Thể lực: %d/%d" % [snapshot.stamina, snapshot.maxStamina]

func _failed() -> void:
	busy = false
	eating = false
	snapshot.clear()
	status.text = "Chưa đọc được kho."
	retry_button.show()
	_update_controls()
