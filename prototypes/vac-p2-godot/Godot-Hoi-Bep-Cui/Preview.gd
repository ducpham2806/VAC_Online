extends Node2D

const CASES := "res://fixtures/cook.json"
const STEAM := preload("res://asset/steam-atlas.png")
const KITCHEN := preload("res://fixtures/kitchen_1.png")
const GRASS := preload("res://fixtures/tile_grass_xuan.png")
const CELL := Vector2(24,28)
const COUNT := 8
const STILL_FRAME := 2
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
var motion_toggle:CheckButton
var reduce_motion:=false
var status:=""

func _ready() -> void:
	texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	cases=JSON.parse_string(FileAccess.get_file_as_string(CASES))
	start(0)
	next_button=_button("Bước tiếp theo",36,advance)
	reopen_button=_button("Nạp ảnh tại mốc này",244,reopen)
	_button("Đổi món và miền",452,func():start(1-route)).name="SwitchRecipe"
	motion_toggle=CheckButton.new()
	motion_toggle.name="MotionToggle"
	motion_toggle.text="Giảm chuyển động"
	motion_toggle.position=Vector2(448,72)
	motion_toggle.custom_minimum_size=Vector2(194,52)
	add_child(motion_toggle)
	motion_toggle.toggled.connect(_set_reduce_motion)

func _set_reduce_motion(enabled:bool) -> void:
	reduce_motion=enabled
	_update_status()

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
	_update_status()

func apply_receipt(row:Dictionary) -> void:
	clock_ms=int(row.at)
	if row.accepted==true:
		recipe=str(row.id) if row.id!=null else ""
		ready_at=int(row.readyAt) if row.readyAt!=null else -1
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

func cooking() -> bool:
	return recipe!="" and ready_at>=0 and clock_ms<ready_at

func steam_frame() -> int:
	if not cooking():return -1
	if reduce_motion:return STILL_FRAME
	return int(clock_ms/FRAME_MS)%COUNT

func ready() -> bool:
	return recipe!="" and ready_at>=0 and clock_ms>=ready_at

func _update_status() -> void:
	if ready():status="Nấu xong · có thể nhận món"
	elif cooking():status="Đang nấu · hơi bếp tĩnh" if reduce_motion else "Đang nấu · hơi bếp đang bay"
	else:status="Bếp nghỉ · không có hơi"
	queue_redraw()

func _process(delta:float) -> void:
	if auto_tick and cooking():
		clock_ms=min(ready_at,clock_ms+maxi(1,int(delta*1000.0)))
		_update_status()

func _draw() -> void:
	var font:=ThemeDB.fallback_font
	draw_string(font,Vector2(36,53),"VAC ONLINE  /  HƠI BẾP THEO GIỜ NẤU",HORIZONTAL_ALIGNMENT_LEFT,-1,24,Color("#fff8eb"))
	draw_string(font,Vector2(36,85),status,HORIZONTAL_ALIGNMENT_LEFT,-1,17,Color("#e0c79a"))
	var name_text:="Cơm Trắng · miền Bắc" if route==0 else "Canh Cải Cá Rô · miền Trung"
	draw_string(font,Vector2(36,119),name_text,HORIZONTAL_ALIGNMENT_LEFT,-1,16,Color("#e0c79a"))
	draw_rect(Rect2(161,139,373,226),Color("#4a2c17"))
	for y in range(2):
		for x in range(5):
			draw_texture_rect(GRASS,Rect2(187+x*64,223+y*64,64,64),false)
	draw_texture_rect(KITCHEN,Rect2(252,153,192,192),false)
	var frame:=steam_frame()
	if frame>=0:
		draw_texture_rect_region(STEAM,Rect2(Vector2(281,197),CELL*3),Rect2(Vector2(frame*CELL.x,0),CELL))
