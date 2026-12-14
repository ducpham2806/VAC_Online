extends "res://Live.gd"

signal farm_requested

const CoopArt := preload("res://CoopArt.gd")
const INK := Color("#513321")
const CREAM := Color("#fff0d1")
const PAPER := Color("#f9e5bf")
const COCOA := Color("#784932")
const OCHRE := Color("#bc823e")
const CARD_HEIGHT := 107.0
const CARD_GAP := 16.0

var show_farm_return := false
var farm_return_button: Button
var art: CoopArt
var board_title := "Chuồng Gà Ri"
var waiting_state := "Chờ lứa kế"
var empty_state := "Ô trống"
var card_width := 265.0
var marker_offset := Vector3(-0.55, 0.37, 1.33)
var cue_offset := Vector3(0.72, 1.12, 0.30)
var states: Array[Label] = []
var card_style := _box(PAPER, 12)
var marker_style := _box(COCOA, 8)
var cue_style := _box(CREAM, 11)

func _ready() -> void:
	_configure_view()
	get_window().content_scale_aspect = Window.CONTENT_SCALE_ASPECT_EXPAND
	add_child(art)
	super._ready()
	title.text = board_title
	_ink(title, 25)
	_ink(status, 17)
	status.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	status.size.x = 330
	for slot in harvest_buttons.size():
		states.append(label("", Vector2.ZERO, 16))
		_ink(states[slot], 16)
		_ink(schedules[slot], 14)
		_button_style(harvest_buttons[slot], COCOA, CREAM)
		harvest_buttons[slot].custom_minimum_size = Vector2(card_width - 30.0, 54)
	_button_style(board_button, PAPER, INK)
	_button_style(clock_button, PAPER, INK)
	_button_style(motion_button, PAPER, INK)
	if show_farm_return:
		farm_return_button = button("Về nông trại", Vector2(25, 55), _return_to_farm)
		farm_return_button.custom_minimum_size = Vector2(140, 54)
		_button_style(farm_return_button, PAPER, INK)
	motion_button.custom_minimum_size.y = 54
	board_button.custom_minimum_size.y = 54
	clock_button.custom_minimum_size.y = 54
	get_viewport().size_changed.connect(_layout)
	_layout()
	_update_controls()

func _configure_view() -> void:
	art = CoopArt.new()

func _exit_tree() -> void:
	get_viewport().size_changed.disconnect(_layout)

func _return_to_farm() -> void:
	if not busy:
		farm_requested.emit()

func _ink(control: Label, size_px: int) -> void:
	control.add_theme_color_override("font_color", INK)
	control.add_theme_font_size_override("font_size", size_px)

func _box(color: Color, radius: int) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = color
	style.set_corner_radius_all(radius)
	style.content_margin_left = 12
	style.content_margin_right = 12
	return style

func _button_style(control: BaseButton, base: Color, ink: Color) -> void:
	control.add_theme_font_size_override("font_size", 15)
	for color_key in ["font_color", "font_hover_color", "font_focus_color", "font_pressed_color"]:
		control.add_theme_color_override(color_key, ink)
	control.add_theme_color_override("font_disabled_color", Color("#f1ddc0") if base == COCOA else INK)
	control.add_theme_stylebox_override("normal", _box(base, 10))
	control.add_theme_stylebox_override("hover", _box(base.lightened(0.10), 10))
	control.add_theme_stylebox_override("pressed", _box(base.darkened(0.09), 10))
	control.add_theme_stylebox_override("disabled", _box(base.lerp(Color("#ac9276"), 0.49), 10))
	var focus := _box(Color.TRANSPARENT, 10)
	focus.set_border_width_all(2)
	focus.border_color = OCHRE
	control.add_theme_stylebox_override("focus", focus)

func _card_position(slot: int) -> Vector2:
	var screen := get_viewport_rect().size
	var stride := card_width + CARD_GAP
	var total := stride * board_size - CARD_GAP
	return Vector2((screen.x - total) * 0.5 + stride * slot, screen.y - 170.0)

func _layout() -> void:
	if not visible:
		return
	var screen := get_viewport_rect().size
	title.position = Vector2(25, 16)
	status.position = Vector2(screen.x - status.size.x - 25, 22)
	for slot in states.size():
		var corner := _card_position(slot)
		states[slot].position = corner + Vector2(15, 5)
		schedules[slot].position = corner + Vector2(15, 26)
		harvest_buttons[slot].position = corner + Vector2(15, 49)
	var button_row_width := board_button.size.x + clock_button.size.x + motion_button.size.x + 16.0
	var start := (screen.x - button_row_width) * 0.5
	board_button.position = Vector2(start, screen.y - 61.0)
	clock_button.position = board_button.position + Vector2(board_button.size.x + 8.0, 0)
	motion_button.position = clock_button.position + Vector2(clock_button.size.x + 8.0, 0)
	if not board_open:
		board_button.position.x = (screen.x - board_button.size.x) * 0.5
	queue_redraw()

func _display_rows() -> Array:
	return current.get("board", []) if board_open else []

func _update_controls() -> void:
	super._update_controls()
	if farm_return_button != null:
		farm_return_button.disabled = busy
	var rows := _display_rows()
	art.show_board(rows)
	for slot in states.size():
		states[slot].visible = not rows.is_empty()
		if rows.is_empty():
			continue
		var row: Dictionary = rows[slot]
		var detail := empty_state if not row.stocked else ("Có thể thu" if row.mature else waiting_state)
		states[slot].text = "Ô %d  ·  %s" % [slot + 1, detail]
		states[slot].add_theme_color_override("font_color", Color("#4a562a") if row.mature else INK)
	motion_button.visible = board_open
	_layout()

func cue_center(slot: int) -> Vector2:
	var progress := float(active.get(slot, 0.0)) / (FRAME * FRAME_COUNT)
	var lift := 0.0 if reduced else progress * 24.0
	return art.project_slot(slot, cue_offset) - Vector2(0, lift)

func _draw() -> void:
	if not board_open or current.is_empty():
		return
	var font := ThemeDB.fallback_font
	var rows := _display_rows()
	for slot in states.size():
		if rows[slot].get("unused", false):
			continue
		var card := _card_position(slot)
		draw_style_box(card_style, Rect2(card, Vector2(card_width, CARD_HEIGHT)))
		var marker := art.project_slot(slot, marker_offset)
		var number := int(rows[slot].get("number", slot + 1))
		draw_style_box(marker_style, Rect2(marker - Vector2(26, 11), Vector2(52, 24)))
		draw_string(font, marker + Vector2(-26, 7), "Ô %d" % number, HORIZONTAL_ALIGNMENT_CENTER, 52, 15, CREAM)
		if frame(slot) < 0:
			continue
		var center := cue_center(slot)
		var text := "+%d %s" % [int(current.get("qty", 1)), yield_name]
		var width := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x
		draw_style_box(cue_style, Rect2(center - Vector2(width * 0.5 + 14.0, 17), Vector2(width + 28.0, 34)))
		draw_string(font, center + Vector2(-width * 0.5, 7), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, INK)
