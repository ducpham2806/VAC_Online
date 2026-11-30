extends Node2D

const CASES := "res://fixtures/cook.json"
const STEAM := preload("res://asset/steam-atlas.png")
const KITCHEN := preload("res://fixtures/kitchen_1.png")
const GRASS := preload("res://fixtures/tile_grass_xuan.png")
const CELL := Vector2(24,28)
const COUNT := 8
const FRAME_MS := 95
var cases: Array
var route:=0
var cursor:=0
var recipe:=""
var ready_at:=-1
var clock_ms:=0
var auto_tick:=true
var next_button:Button
var reopen_button:Button
var status:=""
var bowls:=0
var bowl_label:Label

func _ready() -> void:
	texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	cases=JSON.parse_string(FileAccess.get_file_as_string(CASES))
	bowl_label=Label.new()
	bowl_label.position=Vector2(36,119)
	add_child(bowl_label)
	start(0)
	next_button=_button("Bước tiếp theo",36,advance)
	reopen_button=_button("Nạp ảnh tại mốc này",244,reopen)
	_button("Đổi món và miền",452,func():start(1-route))

func _button(label:String,x:int,callback:Callable) -> Button:
	var b:=Button.new()
	b.text=label
	b.position=Vector2(x,398)
	b.custom_minimum_size=Vector2(190,40)
	add_child(b)
	b.pressed.connect(callback)
	return b

func start(n:int) -> void:
	route=n
	cursor=0
	load_snapshot(cases[route].states[0])
	queue_redraw()

func load_snapshot(row:Dictionary) -> void:
	recipe=str(row.id) if row.id!=null else ""
	ready_at=int(row.readyAt) if row.readyAt!=null else -1
	clock_ms=int(row.at)
	bowls=int(row.bowls)
	_update_status()

func apply_receipt(row:Dictionary) -> void:
	clock_ms=int(row.at)
	if true in row.results:
		recipe=str(row.id) if row.id!=null else ""
		ready_at=int(row.readyAt) if row.readyAt!=null else -1
		bowls=int(row.bowls)
	_update_status()

func reopen() -> void:
	load_snapshot(cases[route].states[cursor])

func advance() -> void:
	var rows:Array=cases[route].states
	if cursor+1>=rows.size():
		start(route)
		return
	cursor+=1
	apply_receipt(rows[cursor])

func steam_frame() -> int:
	if recipe=="" or ready_at<0 or clock_ms>=ready_at:return -1
	return int(clock_ms/FRAME_MS)%COUNT

func ready() -> bool:
	return recipe!="" and ready_at>=0 and clock_ms>=ready_at

func _update_status() -> void:
	bowl_label.text="Cơm đã nhận: %d" % bowls
	if ready():status="Nấu xong · có thể nhận món"
	elif steam_frame()>=0:status="Đang nấu · hơi bếp đang bay"
	else:status="Bếp nghỉ · không có hơi"
	queue_redraw()

func _process(delta:float) -> void:
	if auto_tick and steam_frame()>=0:
		clock_ms=min(ready_at,clock_ms+maxi(1,int(delta*1000.0)))
		_update_status()

func _draw() -> void:
	var font:=ThemeDB.fallback_font
	draw_string(font,Vector2(36,53),"VAC ONLINE  /  NHẬN MÓN, NẤU TIẾP",HORIZONTAL_ALIGNMENT_LEFT,-1,24,Color("#fff8eb"))
	draw_string(font,Vector2(36,85),status,HORIZONTAL_ALIGNMENT_LEFT,-1,17,Color("#e0c79a"))
	var name_text:="Cơm Trắng · miền Bắc" if route==0 else "Cơm Trắng · miền Trung"
	draw_string(font,Vector2(370,119),name_text,HORIZONTAL_ALIGNMENT_LEFT,-1,16,Color("#e0c79a"))
	draw_rect(Rect2(161,139,373,226),Color("#4a2c17"))
	for y in range(2):
		for x in range(5):
			draw_texture_rect(GRASS,Rect2(187+x*64,223+y*64,64,64),false)
	draw_texture_rect(KITCHEN,Rect2(252,153,192,192),false)
	var frame:=steam_frame()
	if frame>=0:
		draw_texture_rect_region(STEAM,Rect2(Vector2(281,197),CELL*3),Rect2(Vector2(frame*CELL.x,0),CELL))
