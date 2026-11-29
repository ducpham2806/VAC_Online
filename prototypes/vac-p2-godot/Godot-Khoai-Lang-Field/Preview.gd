extends Node2D
const PLOT := preload("res://rice_plot.tscn")
const GRASS := preload("res://generated/tile_grass_xuan.png")
const IDS := ["CROP_01", "CROP_06", "CROP_02"]
const CROPS := ["Lúa • PNG gốc", "Khoai Lang Mật • NHÁP", "Rau Muống • PNG gốc"]
const STAGES := ["Mầm", "Cây con", "Lên tán", "Chín"]
var plots: Array[Area2D] = []
var all_frames: Array[Array] = []
var buttons: Array[Button] = []
var field: Node2D
var phase := 0
var wet_button: CheckButton

func _ready() -> void:
	_label("VAC ONLINE   /   ĐỐI CHIẾU NGOÀI RUỘNG", Vector2(24, 20), 21)
	_label("CROP_06 · Khoai Lang Mật (bản nháp, chưa thay asset game)", Vector2(25, 52), 15)
	field = Node2D.new()
	field.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	field.position = Vector2(128, 121)
	field.scale = Vector2(4, 4)
	add_child(field)
	for y in range(2):
		for x in range(3):
			var tile := Sprite2D.new()
			tile.texture = GRASS
			tile.position = Vector2(x * 32 + 8, y * 32 - 10)
			tile.z_index = -2
			field.add_child(tile)
	for i: int in IDS.size():
		var frames: Array[Texture2D] = []
		for stage_idx in range(4):
			var folder := "draft" if IDS[i] == "CROP_06" else "generated"
			frames.append(load("res://%s/%s_%d.png" % [folder, IDS[i], stage_idx]))
		all_frames.append(frames)
		var plot := PLOT.instantiate() as Area2D
		plot.name = IDS[i]
		plot.set("wind_strength", 0.0)
		plot.position = Vector2(8 + 32 * i, 22)
		field.add_child(plot)
		plots.append(plot)
		var title := _label(CROPS[i], Vector2(96 + i * 128, 275), 11)
		title.size = Vector2(128, 22)
		title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	for i: int in STAGES.size():
		var button := Button.new()
		button.position = Vector2(24 + i * 105, 296)
		button.size = Vector2(95, 32)
		button.text = STAGES[i]
		button.toggle_mode = true
		button.pressed.connect(_set_phase.bind(i))
		buttons.append(button)
		add_child(button)
	wet_button = CheckButton.new()
	wet_button.text = "Luống ướt"
	wet_button.position = Vector2(458, 295)
	wet_button.size = Vector2(143, 34)
	wet_button.button_pressed = true
	wet_button.toggled.connect(func(_checked: bool) -> void: _draw_phase())
	add_child(wet_button)
	_set_phase(0)

func _label(title: String, where: Vector2, font_px: int) -> Label:
	var label := Label.new()
	label.position = where
	label.add_theme_font_size_override("font_size", font_px)
	label.text = title
	add_child(label)
	return label

func _set_phase(index: int) -> void:
	phase = index
	for i: int in buttons.size():
		buttons[i].set_pressed_no_signal(i == index)
	_draw_phase()

func _draw_phase() -> void:
	for i: int in plots.size():
		plots[i].call("render", phase, wet_button.button_pressed, false, all_frames[i])
