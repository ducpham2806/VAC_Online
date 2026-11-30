extends Node2D

const RICE := "CROP_01"
const GREENS := "CROP_02"
const RICE_ICON = preload("res://fixtures/CROP_01.png")
const GREENS_ICON = preload("res://fixtures/CROP_02.png")
const ATLAS = preload("res://fixtures/sale-spark.png")
const TINT := Color("#f5dab0")
var fixture: Dictionary = {}
var store: Dictionary = {}
var cursor := 0
var active := ""
var earned := 0
var elapsed := 0.0
var reduced := false
var effective_frame := 0
var note := ""
var rice_two: Button
var rice_one: Button
var greens_one: Button
var reopen_button: Button
var motion: CheckButton
var state_label: Label

func _ready() -> void:
	fixture = JSON.parse_string(FileAccess.get_file_as_string("res://fixtures/sales.json"))
	_restart()
	rice_two = _button("Bán 2 lúa", 34, 300, RICE, 2)
	rice_one = _button("Bán 1 lúa", 218, 300, RICE, 1)
	greens_one = _button("Bán 1 rau muống", 402, 300, GREENS, 1)
	reopen_button = _button("Mở lại kho", 34, 362, "", 0)
	motion = CheckButton.new()
	motion.position = Vector2(245, 363)
	motion.custom_minimum_size = Vector2(210, 43)
	motion.text = "Giảm chuyển động"
	motion.toggled.connect(_set_reduced)
	add_child(motion)
	state_label = Label.new()
	state_label.position = Vector2(34, 415)
	add_child(state_label)
	_update()

func _button(title: String, x: int, y: int, item: String, qty: int) -> Button:
	var b := Button.new()
	b.text = title
	b.position = Vector2(x, y)
	b.custom_minimum_size = Vector2(166, 45)
	if item.is_empty(): b.pressed.connect(_reopen)
	else: b.pressed.connect(_sell.bind(item, qty))
	add_child(b)
	return b

func _restart() -> void:
	store = fixture["begin"].duplicate(true)
	cursor = 0
	note = "Thử theo thứ tự hướng dẫn. Đây là kho giả lập."
	_clear_cue()

func _clear_cue() -> void:
	active = ""
	earned = 0
	elapsed = 0.0
	effective_frame = 0

func _reopen() -> void:
	_clear_cue()
	store = JSON.parse_string(JSON.stringify(store))
	note = "Đã mở lại kho; không phát lại biên nhận."
	_update()

func _set_reduced(value: bool) -> void:
	reduced = value
	_update()

func _sell(item: String, qty: int) -> void:
	_clear_cue()
	var steps: Array = fixture["steps"]
	if cursor >= steps.size():
		note = "Đã hết ví dụ. Mở lại cảnh nếu muốn thử từ đầu."
		_update()
		return
	var row: Dictionary = steps[cursor]
	if row.item != item or int(row.qty) != qty:
		note = "Hãy chọn thao tác tiếp theo như hướng dẫn."
		_update()
		return
	cursor += 1
	if bool(row.ok):
		for entry in row.ledger:
			if entry.reason == "SELL" and entry.currency == "GOLD" and entry.ref == item and int(entry.delta) > 0 and int(entry.balance_after) == int(row.store.gold) and int(entry.delta) == int(row.store.gold) - int(store.gold):
				active = item
				earned = int(entry.delta)
				break
		note = "Bán thành công." if earned > 0 else "Biên nhận không khớp; không hiện hiệu ứng."
	else:
		note = "Không đủ số lượng trong kho; không bán."
	store = row.store.duplicate(true)
	_update()

func _update() -> void:
	effective_frame = 3 if reduced else clampi(int(elapsed * 20.0), 0, 7)
	if state_label != null: state_label.text = note
	queue_redraw()

func _process(delta: float) -> void:
	if not active.is_empty():
		elapsed += delta
		if elapsed >= 0.65: _clear_cue()
		_update()

func _draw() -> void:
	var font := ThemeDB.fallback_font
	draw_string(font, Vector2(34, 47), "BIÊN NHẬN BÁN NHANH", HORIZONTAL_ALIGNMENT_LEFT, -1, 28, TINT)
	draw_string(font, Vector2(34, 77), "Cảnh thử P2 · Kho HTX · không phải dữ liệu tài khoản", HORIZONTAL_ALIGNMENT_LEFT, -1, 15, TINT)
	draw_string(font, Vector2(34, 264), "Bán 2 lúa → thử lại → bán 1 rau → thử lại → bán 1 lúa", HORIZONTAL_ALIGNMENT_LEFT, -1, 16, TINT)
	if store.is_empty(): return
	draw_string(font, Vector2(597, 47), "%d vàng" % int(store.gold), HORIZONTAL_ALIGNMENT_LEFT, -1, 20, TINT)
	_draw_row(Rect2(34, 109, 324, 120), "Lúa", "rice", RICE, RICE_ICON)
	_draw_row(Rect2(381, 109, 324, 120), "Rau Muống", "greens", GREENS, GREENS_ICON)

func _draw_row(rect: Rect2, title: String, field: String, item: String, icon: Texture2D) -> void:
	var font := ThemeDB.fallback_font
	draw_rect(rect, Color("#53341f"))
	draw_rect(rect, Color("#a8794c"), false, 2)
	draw_texture_rect(icon, Rect2(rect.position + Vector2(16, 30), Vector2(56, 56)), false)
	draw_string(font, rect.position + Vector2(95, 50), title, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, TINT)
	draw_string(font, rect.position + Vector2(95, 82), "Kho: %d" % int(store[field]), HORIZONTAL_ALIGNMENT_LEFT, -1, 17, TINT)
	if active == item:
		draw_texture_rect_region(ATLAS, Rect2(rect.position + Vector2(223, 27), Vector2(48, 48)), Rect2(effective_frame * 32, 0, 32, 32))
		draw_string(font, rect.position + Vector2(222, 103), "+%d vàng" % earned, HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color("#fff0a0"))
