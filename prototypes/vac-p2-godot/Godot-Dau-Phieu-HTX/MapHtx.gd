extends "./Live.gd"

signal farm_requested

const INK := Color("#513321")
const PAPER := Color("#fff0d1")
const WOOD := Color("#794a32")
const GREEN := Color("#415b3d")
const CARD_WIDTH := 224.0
const CARD_HEIGHT := 156.0
const CARD_GAP := 13.0

var show_farm_return := false
var farm_return_button: Button
var inventory_label: Label
var card_style := _box(PAPER, 11)

func _ready() -> void:
	board_path = "/htx/board"
	deliver_path = "/htx/deliver"
	port_setting = "VAC_P2_EGGS_PORT"
	default_port = "8800"
	get_window().content_scale_aspect = Window.CONTENT_SCALE_ASPECT_EXPAND
	super._ready()
	title.text = "Bảng phiếu HTX"
	inventory_label = Label.new()
	add_child(inventory_label)
	_ink(title, 25)
	_ink(inventory_label, 17)
	_ink(caption, 15)
	_ink(receipt_line, 15)
	receipt_line.hide()
	if show_farm_return:
		farm_return_button = make_button("Về nông trại", Vector2(25, 56), _return_to_farm)
		_style_button(farm_return_button, false)
	for action in delivery_buttons:
		_style_button(action, true)
		action.custom_minimum_size.x = CARD_WIDTH - 26.0
	_style_button(board_button, false)
	_style_button(motion_button, false)
	get_viewport().size_changed.connect(_layout)
	_layout()
	_update_buttons()

func _exit_tree() -> void:
	get_viewport().size_changed.disconnect(_layout)

func _return_to_farm() -> void:
	if not busy:
		farm_requested.emit()

func _ink(label: Label, size_px: int) -> void:
	label.add_theme_color_override("font_color", INK)
	label.add_theme_font_size_override("font_size", size_px)

func _box(color: Color, radius: int) -> StyleBoxFlat:
	var fill := StyleBoxFlat.new()
	fill.bg_color = color
	fill.set_corner_radius_all(radius)
	fill.content_margin_left = 12.0
	fill.content_margin_right = 12.0
	return fill

func _style_button(control: BaseButton, primary: bool) -> void:
	var fill := WOOD if primary else PAPER
	var ink := PAPER if primary else INK
	for color_key in ["font_color", "font_hover_color", "font_focus_color", "font_pressed_color"]:
		control.add_theme_color_override(color_key, ink)
	control.add_theme_color_override("font_disabled_color", PAPER if primary else INK)
	control.add_theme_font_size_override("font_size", 15)
	control.add_theme_stylebox_override("normal", _box(fill, 9))
	control.add_theme_stylebox_override("hover", _box(fill.lightened(0.12), 9))
	control.add_theme_stylebox_override("pressed", _box(fill.darkened(0.12), 9))
	control.add_theme_stylebox_override("disabled", _box(Color("#a18364") if primary else PAPER, 9))
	var focus := _box(Color.TRANSPARENT, 9)
	focus.set_border_width_all(2)
	focus.border_color = Color("#bd8747")
	control.add_theme_stylebox_override("focus", focus)
	control.custom_minimum_size.y = 54.0

func _card_origin(slot: int) -> Vector2:
	var width := (CARD_WIDTH + CARD_GAP) * delivery_buttons.size() - CARD_GAP
	return Vector2((get_viewport_rect().size.x - width) * 0.5 + (CARD_WIDTH + CARD_GAP) * slot, 156.0)

func _layout() -> void:
	if not visible:
		return
	title.position = Vector2(25, 16)
	inventory_label.position = Vector2(25, 116)
	caption.position = Vector2(68 if board_snapshot.get("ok", false) else 25, 386)
	for slot in delivery_buttons.size():
		delivery_buttons[slot].position = _card_origin(slot) + Vector2(13, CARD_HEIGHT + 8)
	var right := get_viewport_rect().size.x - 25.0
	motion_button.position = Vector2(right - motion_button.size.x, 56)
	board_button.position = Vector2(motion_button.position.x - board_button.size.x - 8.0, 56)
	queue_redraw()

func _show_status(snapshot: Dictionary, accepted: bool) -> void:
	caption.text = receipt_line.text if accepted and active_slot >= 0 else str(snapshot.get("message", ""))

func _update_buttons() -> void:
	super._update_buttons()
	if farm_return_button != null:
		farm_return_button.disabled = busy
	if inventory_label != null and not board_snapshot.is_empty():
		inventory_label.text = "Kho · %d lúa   %d cá   %d trứng     |     %d vàng" % [
			board_snapshot.rice, board_snapshot.fish, board_snapshot.eggs, board_snapshot.wallet,
		]
		_layout()

func _draw() -> void:
	draw_rect(get_viewport_rect(), Color("#e9d5b4"))
	if not board_open or current.is_empty():
		return
	var font := ThemeDB.fallback_font
	for slot in current.board.size():
		var origin := _card_origin(slot)
		var order: Variant = current.board[slot]
		draw_style_box(card_style, Rect2(origin, Vector2(CARD_WIDTH, CARD_HEIGHT)))
		if order == null:
			draw_string(font, origin + Vector2(13, 25), "Chưa có phiếu", HORIZONTAL_ALIGNMENT_LEFT, -1, 17, INK)
			continue
		draw_string(font, origin + Vector2(13, 25), "Phiếu #%d" % int(order.id), HORIZONTAL_ALIGNMENT_LEFT, -1, 18, INK)
		for index in order.lines.size():
			var line: Dictionary = order.lines[index]
			var ink := GREEN if int(line.have) >= int(line.qty) else INK
			var detail := "%s/%s · %s" % [int(line.have), int(line.qty), line.name]
			draw_string(font, origin + Vector2(13, 51 + 22 * index), detail, HORIZONTAL_ALIGNMENT_LEFT, CARD_WIDTH - 26.0, 14, ink)
		var reward := "Thưởng %d vàng · %d XP" % [int(order.reward), int(order.xp)]
		draw_string(font, origin + Vector2(13, 139), reward, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, INK)
	if active_slot >= 0:
		draw_texture_rect_region(ATLAS, Rect2(25, 380, 34, 34), Rect2(frame() * 24, 0, 24, 24))
