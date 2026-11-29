extends Node2D

const FX := preload("res://asset/SowFx.gd")
const RICE := preload("res://generated/CROP_01_0.png")
const GREENS := preload("res://generated/CROP_02_0.png")
const SOIL := preload("res://generated/tile_tilled_dry.png")
const GRASS := preload("res://generated/tile_grass_xuan.png")
var field: Node2D
var samples: Array
var effects: Dictionary = {}
var grains: Dictionary = {}
var accepted: Dictionary = {}
var start: Button
var status: Label
var step_idx := 0

func _ready() -> void:
	samples = JSON.parse_string(FileAccess.get_file_as_string("res://generated/sow-sample.json"))
	field = Node2D.new()
	field.position = Vector2(195,232)
	field.scale = Vector2(4,4)
	add_child(field)
	_label("VAC ONLINE / BỤI HẠT KHI GIEO",Vector2(30,26),25)
	_label("AR-31 · hạt rơi rồi bụi đất tản đúng ô.",Vector2(31,65),16)
	for i in range(2):
		var id: String = samples[0].plotIds[i]
		var cell := Node2D.new()
		cell.position = Vector2(32*i+9,0)
		field.add_child(cell)
		_spawn(cell,GRASS,Vector2(0,-24),true).scale = Vector2(1,0.5)
		_spawn(cell,SOIL,Vector2.ZERO,true)
		grains[id]=_spawn(cell,RICE,Vector2(-16,-33),false)
		grains[id].hide()
		var fx := FX.new()
		fx.position=Vector2(0,4)
		fx.texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
		cell.add_child(fx)
		effects[id]=fx
	_label("Ruộng gốc",Vector2(199,308),16)
	_label("Ruộng khai",Vector2(331,308),16)
	start=Button.new()
	start.position=Vector2(31,350)
	start.size=Vector2(160,42)
	start.text="Bước tiếp theo"
	start.pressed.connect(_step)
	add_child(start)
	status=_label("Xem 4 dấu nhận từ engine thử.",Vector2(210,359),15)

func _label(caption:String,at:Vector2,px:int)->Label:
	var l:=Label.new()
	l.text=caption
	l.position=at
	l.add_theme_font_size_override("font_size",px)
	add_child(l)
	return l

func _spawn(parent:Node2D,texture:Texture2D,at:Vector2,centered:bool)->Sprite2D:
	var s:=Sprite2D.new()
	s.texture=texture
	s.position=at
	s.centered=centered
	parent.add_child(s)
	return s

func _step() -> void:
	if step_idx>=samples[0].receipts.size():
		for id: String in grains:
			grains[id].hide()
			effects[id].advance(1.0)
		accepted.clear()
		step_idx=0
		return
	var receipt: Dictionary = samples[0].receipts[step_idx]
	status.text="Gieo được, đúng ô." if accept(receipt) else "Không phát hiệu ứng."
	step_idx+=1

func accept(receipt: Dictionary) -> bool:
	var id: String=receipt.tileId
	if not receipt.ok or receipt.source!="PLANT" or not effects.has(id) or accepted.has(receipt.serial) or receipt.cropId not in ["CROP_01","CROP_02"]:
		return false
	accepted[receipt.serial]=true
	grains[id].texture=RICE if receipt.cropId=="CROP_01" else GREENS
	grains[id].show()
	effects[id].trigger()
	return true

# Restore shows already-planted art but never synthesizes a success receipt.
func restore_demo_snapshot(rows: Array) -> void:
	for row: Dictionary in rows:
		if grains.has(row.tileId) and row.cropId in ["CROP_01","CROP_02"]:
			grains[row.tileId].texture=RICE if row.cropId=="CROP_01" else GREENS
			grains[row.tileId].show()
