extends Node2D
const CASES := "res://fixtures/repair.json"
const DUST := preload("res://asset/dust-atlas.png")
const BEFORE := preload("res://fixtures/well_0.png")
const AFTER := preload("res://fixtures/well_1.png")
const GRASS := preload("res://fixtures/tile_grass_xuan.png")
const CENTER := Vector2(348,253)
const STEP := 0.0625
const COUNT := 8
var data: Dictionary
var watch: int=0
var cursor: int=0
var elapsed: float=-1.0
var repaired: bool=false
var serials := {}
var auto_tick: bool=true
var caption: String

func _ready() -> void:
	texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	open_case(0)
	for i in range(3):
		var b := Button.new()
		b.text=["Bước tiếp theo","Nạp ảnh đã sửa","Đổi mẫu thiếu vật tư"][i]
		b.custom_minimum_size=Vector2(192,42)
		b.position=Vector2(45+203*i,395)
		add_child(b)
		if i==0:b.pressed.connect(advance)
		elif i==1:b.pressed.connect(func():restore(data.restored))
		else:b.pressed.connect(func():open_case(1-watch))
func open_case(i:int) -> void:
	watch=i
	data=JSON.parse_string(FileAccess.get_file_as_string(CASES))[i]
	repaired=false
	elapsed=-1.0
	cursor=0
	serials.clear()
	caption="Mẫu thiếu Xu" if data.shortGold else "Mẫu thiếu Đá"
	queue_redraw()
func accept(r:Dictionary) -> bool:
	var id:=int(r.get("id",0))
	if id<=0 or serials.has(id):
		return false
	serials[id]=true
	if r.get("kind")!="REPAIR" or r.get("structure")!="WELL":
		return false
	if not r.get("ok",false) or not r.get("repaired",false):
		return false
	if repaired:
		return false
	elapsed=0
	repaired=true
	queue_redraw()
	return true
func restore(fixed:bool) -> void:
	repaired=fixed
	elapsed=-1.0
	caption="Nạp ảnh chụp, không phát lại bụi"
	queue_redraw()
func advance() -> void:
	if cursor>=data.receipts.size():
		open_case(watch)
		return
	var r:Dictionary=data.receipts[cursor]
	cursor+=1
	if accept(r):
		caption="Sửa Giếng thành công"
	elif r.ok:
		caption="Đã bù vật tư · chưa sửa Giếng"
	else:
		caption="Chưa sửa · không phát bụi"
	queue_redraw()
func frame() -> int:
	if elapsed<0:return -1
	return mini(COUNT-1,int(floor(elapsed/STEP)))
func tick(delta:float) -> void:
	if elapsed<0:return
	elapsed+=delta
	if elapsed>=COUNT*STEP:elapsed=-1.0
	queue_redraw()
func _process(delta:float) -> void:
	if auto_tick:tick(delta)
func _draw() -> void:
	var font:=ThemeDB.fallback_font
	draw_string(font,Vector2(40,48),"VAC ONLINE  /  BỤI ĐÁ KHI SỬA GIẾNG",HORIZONTAL_ALIGNMENT_LEFT,-1,24,Color("#fff8eb"))
	draw_string(font,Vector2(40,80),caption,HORIZONTAL_ALIGNMENT_LEFT,-1,17,Color("#e0c79a"))
	draw_rect(Rect2(125,107,446,251),Color("#4a2c17"))
	draw_texture_rect(GRASS,Rect2(137,271,422,75),false)
	draw_texture_rect(AFTER if repaired else BEFORE,Rect2(CENTER-Vector2(96,135),Vector2(192,240)),false)
	if frame()>=0:
		draw_texture_rect_region(DUST,Rect2(CENTER-Vector2(40,22),Vector2(80,56)),Rect2(frame()*20,0,20,14))
