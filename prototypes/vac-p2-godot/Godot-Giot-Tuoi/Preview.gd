extends Node2D
const GRASS := preload("res://pinned/tile_grass_xuan.png")
const DRY := preload("res://pinned/tile_tilled_dry.png")
const WET := preload("res://pinned/tile_tilled_wet.png")
const RICE := preload("res://pinned/CROP_01_1.png")
const DROP := preload("res://asset/WaterDrop.tscn")
var stage: Node2D
var plots: Dictionary = {}
var water: Dictionary = {}
var accepted: Dictionary = {}
var ok_a: Button
var ok_b: Button
var miss: Button
var reset: Button
var status: Label

func _ready() -> void:
	_hint("VAC / GIỌT TƯỚI 8 × 8", Vector2(27, 24), 23)
	_hint("AR-31 · mẫu hiệu ứng cục bộ, không gửi thao tác", Vector2(28, 58), 16)
	stage = Node2D.new()
	stage.position = Vector2(184, 153)
	stage.scale = Vector2(4, 4)
	add_child(stage)
	for row in range(2):
		for col in range(2):
			_sprite(stage, GRASS, Vector2(col * 32 + 16, row * 32 + 2), false)
	for i in range(2):
		var id := "A" if i == 0 else "B"
		var plot := Node2D.new()
		plot.position = Vector2(i * 32 + 16, 34)
		stage.add_child(plot)
		plots[id] = _sprite(plot, DRY, Vector2.ZERO, false)
		_sprite(plot, RICE, Vector2(-16, -33), true)
		var fx := DROP.instantiate() as Node2D
		fx.position = Vector2(9, 8)
		plot.add_child(fx)
		water[id] = fx
	ok_a = _button("Tưới ô A", 27)
	ok_b = _button("Tưới ô B", 172)
	miss = _button("Tưới bị từ chối", 317)
	reset = _button("Đặt lại", 462)
	ok_a.pressed.connect(func() -> void: receive_demo("A1", "A", "WATER", true))
	ok_b.pressed.connect(func() -> void: receive_demo("B1", "B", "WATER", true))
	miss.pressed.connect(func() -> void: receive_demo("N1", "A", "WATER", false))
	reset.pressed.connect(func() -> void: get_tree().reload_current_scene())
	status = _hint("Chọn một ô để xem hiệu ứng một lần.", Vector2(28, 365), 15)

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

# Synthetic visual acknowledgments only; no transport/state/data from VAC.
func receive_demo(receipt_id: String, cell: String, action: String, approved: bool) -> void:
	if not approved or action != "WATER" or not water.has(cell) or accepted.has(receipt_id):
		status.text = "Không phát hiệu ứng cho thao tác này."
		return
	accepted[receipt_id] = true
	plots[cell].texture = WET
	water[cell].start_visual()
	status.text = "Hiệu ứng tưới trên ô %s." % cell
