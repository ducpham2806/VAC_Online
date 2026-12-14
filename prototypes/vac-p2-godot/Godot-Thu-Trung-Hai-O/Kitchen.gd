extends Node2D

signal farm_requested

const KitchenArt := preload("res://KitchenArt.gd")
const INK := Color("#513321")
const PAPER := Color("#fff0d1")
const COCOA := Color("#794a32")
static var reduced_motion := false
# The Web font lacks the pictographs surrounding dish names and receipts.
var icons := RegEx.create_from_string("[\\x{1F000}-\\x{1FAFF}\\x{2600}-\\x{27BF}\\x{FE0F}]")
var show_farm_return := false
var farm_return_button: Button
var cook_button: Button
var collect_button: Button
var clock_button: Button
var reload_button: Button
var motion_button: CheckButton
var dish_title: Label
var stock: Label
var stage: Label
var feedback: Label
var panel: PanelContainer
var art := KitchenArt.new()
var request: Node
var snapshot: Dictionary = {}
var busy := false
var board_open := false

func _ready() -> void:
	get_window().content_scale_aspect = Window.CONTENT_SCALE_ASPECT_EXPAND
	add_child(art)
	var title := _label("Bếp Củi", 25)
	title.position = Vector2(25, 16)
	add_child(title)
	if show_farm_return:
		farm_return_button = _button("Về nông trại", _return_to_farm, false)
		farm_return_button.position = Vector2(25, 55)
		add_child(farm_return_button)
	motion_button = CheckButton.new()
	motion_button.text = "Giảm chuyển động"
	motion_button.custom_minimum_size.y = 54
	for key in ["font_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color"]:
		motion_button.add_theme_color_override(key, INK)
	motion_button.button_pressed = reduced_motion
	art.set_reduced_motion(reduced_motion)
	motion_button.toggled.connect(func(enabled: bool) -> void:
		reduced_motion = enabled
		art.set_reduced_motion(enabled)
	)
	add_child(motion_button)
	panel = PanelContainer.new()
	panel.custom_minimum_size.x = 304
	panel.add_theme_stylebox_override("panel", _fill(PAPER, 15, 16))
	add_child(panel)
	var sheet := VBoxContainer.new()
	sheet.add_theme_constant_override("separation", 9)
	panel.add_child(sheet)
	dish_title = _label("Cơm Trắng", 22)
	sheet.add_child(dish_title)
	stock = _label("", 16)
	sheet.add_child(stock)
	stage = _label("", 17)
	sheet.add_child(stage)
	feedback = _label("", 14)
	feedback.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	feedback.custom_minimum_size.y = 40
	sheet.add_child(feedback)
	cook_button = _button("Nấu Cơm Trắng", _send.bind("/cook", HTTPClient.METHOD_POST))
	collect_button = _button("Nhận cơm", _send.bind("/collect", HTTPClient.METHOD_POST))
	clock_button = _button("Tới mốc nấu xong (thử)", _send.bind("/advance", HTTPClient.METHOD_POST), false)
	reload_button = _button("Đọc lại bếp", _send.bind(""), false)
	for control in [cook_button, collect_button, clock_button, reload_button]:
		sheet.add_child(control)
	var web := get_node_or_null("/root/P2Web")
	request = web.create_request() if web != null else HTTPRequest.new()
	request.timeout = 4.0
	request.request_completed.connect(_receive)
	add_child(request)
	get_viewport().size_changed.connect(_layout)
	_layout()
	_send("")

func _exit_tree() -> void:
	get_viewport().size_changed.disconnect(_layout)

func _layout() -> void:
	if not visible:
		return
	motion_button.position = Vector2(20, get_viewport_rect().size.y - 63)
	panel.position = Vector2(get_viewport_rect().size.x * 0.5 + 31.0, 76.0)

func _return_to_farm() -> void:
	if not busy:
		farm_requested.emit()

func _label(caption: String, points: int) -> Label:
	var control := Label.new()
	control.text = caption
	control.add_theme_color_override("font_color", INK)
	control.add_theme_font_size_override("font_size", points)
	return control

func _fill(color: Color, radius: int, padding: float) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = color
	style.set_corner_radius_all(radius)
	for side in [SIDE_LEFT, SIDE_RIGHT, SIDE_TOP, SIDE_BOTTOM]:
		style.set_content_margin(side, padding)
	return style

func _button(caption: String, action: Callable, primary := true) -> Button:
	var control := Button.new()
	control.text = caption
	control.custom_minimum_size.y = 54
	control.add_theme_font_size_override("font_size", 16)
	var fill := COCOA if primary else Color("#e5c596")
	var ink := PAPER if primary else INK
	for name_key in ["font_color", "font_hover_color", "font_focus_color", "font_pressed_color"]:
		control.add_theme_color_override(name_key, ink)
	control.add_theme_color_override("font_disabled_color", PAPER)
	control.add_theme_stylebox_override("normal", _fill(fill, 8, 10))
	control.add_theme_stylebox_override("hover", _fill(fill.lightened(0.09), 8, 10))
	control.add_theme_stylebox_override("pressed", _fill(fill.darkened(0.09), 8, 10))
	control.add_theme_stylebox_override("disabled", _fill(Color("#aa9070"), 8, 10))
	control.pressed.connect(action)
	return control

func _send(path: String, method := HTTPClient.METHOD_GET) -> void:
	if busy:
		return
	busy = true
	feedback.text = "Đang đọc bếp…" if path.is_empty() else "Đang gửi thao tác…"
	_render()
	var port := OS.get_environment("VAC_P2_EGGS_PORT")
	var url := "http://127.0.0.1:%s/kitchen%s" % [port if not port.is_empty() else "8800", path]
	if request.request(url, [], method) != OK:
		_fail()

func _receive(result: int, code: int, _headers: PackedStringArray, body: PackedByteArray) -> void:
	if result != HTTPRequest.RESULT_SUCCESS or code != 200:
		_fail()
		return
	var decoded := JSON.new()
	if decoded.parse(body.get_string_from_utf8()) != OK or not decoded.data is Dictionary:
		_fail()
		return
	snapshot = decoded.data
	busy = false
	board_open = true
	var started: bool = snapshot.get("ok", false) and snapshot.get("state") == "cooking"
	var receipt := str(snapshot.get("message", "")).replace("💎", "ngọc")
	feedback.text = "" if started else icons.sub(receipt, "", true).replace("[ ", "[").strip_edges()
	_render()

func _fail() -> void:
	busy = false
	board_open = false
	snapshot.clear()
	feedback.text = "Chưa đọc được bếp."
	_render()

func _render() -> void:
	feedback.visible = not feedback.text.is_empty()
	var state := str(snapshot.get("state", ""))
	var is_soup := bool(snapshot.get("isSoup", false))
	art.show_state(state, is_soup)
	collect_button.text = "Nhận canh" if is_soup else "Nhận cơm"
	var active_dish: Variant = snapshot.get("dishName")
	dish_title.text = str(active_dish) if active_dish != null else "Cơm Trắng"
	if farm_return_button != null:
		farm_return_button.disabled = busy
	cook_button.visible = board_open and state == "idle"
	collect_button.visible = board_open and state != "idle"
	clock_button.visible = board_open and state == "cooking"
	reload_button.visible = not board_open
	for control in [cook_button, collect_button, clock_button, reload_button]:
		control.disabled = busy
	stock.text = ""
	stage.text = ""
	if not board_open:
		return
	stock.text = "Lúa trong Kho: %d · Cần %d\nCơm Trắng trong Kho: %d" % [
		int(snapshot.rice), int(snapshot.riceCost), int(snapshot.cookedRice),
	]
	if is_soup:
		stock.text = "Cá rô đồng trong Kho: %d\nCanh trong Kho: %d" % [int(snapshot.fish), int(snapshot.soup)]
	match state:
		"cooking":
			var minutes := ceili((int(snapshot.readyAt) - int(snapshot.at)) / 60000.0)
			stage.text = "Đang nấu · còn %d phút" % minutes
		"ready":
			stage.text = "Đã chín · có thể nhận canh" if is_soup else "Đã chín · có thể nhận cơm"
		_:
			stage.text = "Bếp trống"
