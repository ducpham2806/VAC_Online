extends Node2D

const STOCK := preload("res://animal_slot.tscn")
const NEW := preload("res://asset/FishSurface.tscn")
const GRASS := preload("res://generated/tile_grass_xuan.png")
const SPRITES: Array[Texture2D] = [preload("res://generated/AQUA_01_0.png"),preload("res://generated/AQUA_01_1.png")]
var left: Node2D
var right: Node2D
var start: Button
var status: Label

func _ready() -> void:
	_label("VAC / CÁ RÔ NỔI MẶT NƯỚC",Vector2(28,21),24)
	_label("Bọt nước chỉ lúc cá nổi, không báo tới lứa.",Vector2(30,57),16)
	left = _tank(Vector2(183,216),STOCK)
	right = _tank(Vector2(508,216),NEW)
	_label("Hiệu ứng gốc",Vector2(29,352),15)
	_label("Giữ gốc + bọt thử",Vector2(354,352),15)
	start = Button.new()
	start.text = "Xem lượt cá nổi"
	start.position = Vector2(28,388)
	start.size = Vector2(155,41)
	start.pressed.connect(_begin)
	add_child(start)
	status = _label("Hai cá chạy cùng nhịp để dễ so.",Vector2(206,399),15)
	_reset(left)
	_reset(right)

func _label(msg: String, where: Vector2, font: int) -> Label:
	var t := Label.new()
	t.text = msg
	t.position = where
	t.add_theme_font_size_override("font_size",font)
	add_child(t)
	return t

func _tank(where: Vector2, prefab: PackedScene) -> Node2D:
	var tank := Node2D.new()
	tank.position = where
	tank.scale = Vector2(4,4)
	add_child(tank)
	for x in range(2):
		for y in range(2):
			var grass := Sprite2D.new()
			grass.texture = GRASS
			grass.position = Vector2(-16+32*x,-16+32*y)
			tank.add_child(grass)
	var surface := ColorRect.new()
	surface.position = Vector2(-29,-26)
	surface.size = Vector2(58,53)
	surface.color = Color("#2E8B8D")
	surface.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tank.add_child(surface)
	var fish := prefab.instantiate() as Node2D
	tank.add_child(fish)
	fish.setup(SPRITES,true,"AQUA_01")
	return fish

func _reset(fish: Node2D) -> void:
	fish.render(-1,false,false,[])
	fish.render(0,false,false,[])
	fish._enter("SUBMERGED",0.20)
	fish.set_process(false)

func _begin() -> void:
	_reset(left)
	_reset(right)
	left.set_process(true)
	right.set_process(true)
	status.text = "Đang xem: lặn → nổi → nhảy → lặn."
