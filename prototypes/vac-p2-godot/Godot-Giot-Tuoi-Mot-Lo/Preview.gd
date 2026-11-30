extends Node2D
const GRASS := preload("res://pinned/tile_grass_xuan.png")
const DRY := preload("res://pinned/tile_tilled_dry.png")
const WET := preload("res://pinned/tile_tilled_wet.png")
const RICE := preload("res://pinned/CROP_01_1.png")
const DROP := preload("res://asset/WaterDrop.tscn")
var stage: Node2D
var plots: Dictionary = {}
var water: Dictionary = {}
var fixture: Dictionary = {}
var accepted: Array[String] = []
var phase := 0
var water_batch: Button
var reopen: Button
var repair: Button
var reset: Button
var reduced: CheckButton
var status: Label

func _ready() -> void:
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://fixtures/water.json"))
	if parsed is Dictionary:
		fixture = parsed
	_hint("VAC / GIỌT TƯỚI THEO BIÊN NHẬN", Vector2(27, 24), 23)
	_hint("P2 · Hai ô Lúa cùng một lô thao tác · Không gửi tới máy chủ", Vector2(28, 58), 16)
	stage = Node2D.new()
	stage.position = Vector2(184, 153)
	stage.scale = Vector2(4, 4)
	add_child(stage)
	for row in range(2):
		for col in range(2):
			_sprite(stage, GRASS, Vector2(col * 32 + 16, row * 32 + 2), false)
	for i in range(2):
		var id: String = fixture.get("cells", ["A", "B"])[i]
		var plot := Node2D.new()
		plot.position = Vector2(i * 32 + 16, 34)
		stage.add_child(plot)
		plots[id] = _sprite(plot, DRY, Vector2.ZERO, false)
		_sprite(plot, RICE, Vector2(-16, -33), true)
		var fx := DROP.instantiate() as Node2D
		fx.position = Vector2(9, 8)
		plot.add_child(fx)
		water[id] = fx
		_hint("Ô A" if i == 0 else "Ô B", Vector2(226 + i*128, 322), 16)
	water_batch = _button("Tưới A rồi B", 27)
	reopen = _button("Mở lại khoảnh", 172)
	repair = _button("Sửa giếng", 317)
	reset = _button("Đặt lại", 462)
	reduced = CheckButton.new()
	reduced.text = "Giảm chuyển động"
	reduced.position = Vector2(28, 84)
	add_child(reduced)
	water_batch.pressed.connect(_water_batch)
	reopen.pressed.connect(_reopen)
	repair.pressed.connect(_repair)
	reset.pressed.connect(func() -> void: get_tree().reload_current_scene())
	status = _hint("Bấm tưới trước khi sửa giếng.", Vector2(28, 365), 15)
	_render_soil(fixture.get("initial", []))
	_refresh_buttons()

func _hint(message: String, where: Vector2, size: int) -> Label:
	var v := Label.new()
	v.text = message
	v.position = where
	v.add_theme_font_size_override("font_size", size)
	add_child(v)
	return v

func _button(message: String, x: float) -> Button:
	var b := Button.new()
	b.text = message
	b.position = Vector2(x, 398)
	b.size = Vector2(134, 42)
	add_child(b)
	return b

func _sprite(parent: Node2D, art: Texture2D, where: Vector2, corner: bool) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = art
	s.position = where
	s.centered = not corner
	parent.add_child(s)
	return s

# Detached replay: requests and responses are emitted by the slice dispatcher in QA.
func _animate_receipt(stage_result: Dictionary) -> void:
	var actions: Array = stage_result.get("actions", [])
	var results: Array = stage_result.get("results", [])
	var after: Array = stage_result.get("wet", [])
	var cells: Array = fixture.get("cells", [])
	for result: Dictionary in results:
		var raw_index: Variant = result.get("index")
		if not (raw_index is float or raw_index is int):
			continue
		var index := int(raw_index)
		if raw_index != index or index < 0 or index >= actions.size() or result.get("ok") != true:
			continue
		var action: Dictionary = actions[index]
		var id: String = action.get("tileId", "")
		var slot := cells.find(id)
		if action.get("type") != "WATER" or slot < 0 or slot >= after.size() or after[slot] != true:
			continue
		if plots[id].texture == WET or accepted.has(id):
			continue
		accepted.append(id)
		if reduced.button_pressed:
			water[id].show_static()
		else:
			water[id].start_visual()
	_render_soil(after)

func _render_soil(wet: Array) -> void:
	var cells: Array = fixture.get("cells", [])
	for i in range(mini(cells.size(), wet.size())):
		plots[cells[i]].texture = WET if wet[i] == true else DRY

func _water_batch() -> void:
	if phase not in [0, 3, 4]:
		return
	var step := "first" if phase == 0 else ("second" if phase == 3 else "repeated")
	_animate_receipt(fixture[step])
	match phase:
		0:
			phase = 1
			status.text = "A đã tưới. B chưa tưới: cần sửa giếng để làm cả lô."
		3:
			phase = 4
			status.text = "A đã ướt từ trước. Chỉ B vừa được tưới."
		4:
			status.text = "Cả hai đã tưới; không có hiệu ứng mới."
	_refresh_buttons()

func _reopen() -> void:
	if phase != 1:
		return
	for fx: Node2D in water.values():
		fx.clear_visual()
	_render_soil(fixture["reopened"])
	phase = 2
	status.text = "Đã mở lại: A ướt, B khô. Không phát lại giọt."
	_refresh_buttons()

func _repair() -> void:
	if phase != 2:
		return
	_animate_receipt(fixture["fixed"])
	phase = 3
	status.text = "Giếng đã sửa. Bấm tưới lại để thử lô thứ hai."
	_refresh_buttons()

func _refresh_buttons() -> void:
	water_batch.disabled = fixture.is_empty() or phase not in [0, 3, 4]
	reopen.disabled = phase != 1
	repair.disabled = phase != 2
