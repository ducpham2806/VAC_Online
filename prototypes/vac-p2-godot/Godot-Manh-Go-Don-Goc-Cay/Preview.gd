extends Node2D

const CASES := "res://fixtures/clear.json"
const FX := preload("res://asset/chips-atlas.png")
const TREE := preload("res://fixtures/xoan_0.png")
const GRASS := preload("res://fixtures/tile_grass_xuan.png")
const CENTERS := [Vector2(217,290),Vector2(474,290)]
const STEP := 0.06
const COUNT := 9
const CELL := Vector2(32,24)
var cases: Array
var route := 0
var cursor := 0
var targets: Array
var seen := {}
var cleared := {}
var playing := {}
var running := true
var caption := ""
var next_button: Button
var restore_button: Button

func _ready() -> void:
	texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	cases=JSON.parse_string(FileAccess.get_file_as_string(CASES))
	start(0)
	next_button=_button("Bước tiếp theo",36,advance)
	restore_button=_button("Nạp ảnh cuối",244,restore)
	_button("Đổi thứ tự cây",452,func():start(1-route))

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
	targets=[cases[0].primary,cases[0].neighbor]
	seen.clear()
	cleared.clear()
	playing.clear()
	caption="Hai gốc cây · có thể dọn theo hai thứ tự"
	queue_redraw()

func play_receipt(r:Dictionary) -> bool:
	var serial:=int(r.get("serial",0))
	var id:=str(r.get("obstacleId",""))
	if serial<=0 or seen.has(serial):
		return false
	seen[serial]=true
	if r.get("action")!="CLEAR" or r.get("kind")!="TREE" or not targets.has(id):
		return false
	if not r.get("accepted",false) or not r.get("cleared",false) or cleared.has(id):
		return false
	cleared[id]=true
	playing[id]=0.0
	queue_redraw()
	return true

func restore() -> void:
	playing.clear()
	cleared.clear()
	for id in cases[route].savedCleared:
		if targets.has(id):cleared[id]=true
	cursor=cases[route].receipts.size()
	caption="Nạp ảnh cuối · không phát lại mảnh gỗ"
	queue_redraw()

func advance() -> void:
	if cursor>=cases[route].receipts.size():
		start(route)
		return
	var receipt:Dictionary=cases[route].receipts[cursor]
	cursor+=1
	if play_receipt(receipt):
		caption="Dọn xong gốc cây · mảnh gỗ bật một lần"
	elif receipt.accepted:
		caption="Đã dọn đá · không phát mảnh gỗ"
	else:
		caption="Dọn bị từ chối · không phát hiệu ứng"
	queue_redraw()

func frame(id:String) -> int:
	return mini(COUNT-1,int(floor(playing[id]/STEP))) if playing.has(id) else -1

func tick(delta:float) -> void:
	for id in playing.keys():
		playing[id]+=delta
		if playing[id]>=STEP*COUNT:playing.erase(id)
	queue_redraw()

func _process(delta:float) -> void:
	if running and not playing.is_empty():tick(delta)

func _draw() -> void:
	var font:=ThemeDB.fallback_font
	draw_string(font,Vector2(36,53),"VAC ONLINE  /  MẢNH GỖ KHI DỌN GỐC CÂY",HORIZONTAL_ALIGNMENT_LEFT,-1,23,Color("#fff8eb"))
	draw_string(font,Vector2(36,85),caption,HORIZONTAL_ALIGNMENT_LEFT,-1,17,Color("#e0c79a"))
	for i in range(targets.size()):
		var c:Vector2=CENTERS[i]
		var id:String=targets[i]
		draw_rect(Rect2(c-Vector2(109,170),Vector2(218,227)),Color("#4a2c17"))
		for y in range(2):
			for x in range(3):
				draw_texture_rect(GRASS,Rect2(c-Vector2(96,72)+Vector2(x*64,y*64),Vector2(64,64)),false)
		if not cleared.has(id):
			draw_texture_rect(TREE,Rect2(c-Vector2(96,163),Vector2(192,224)),false)
		if frame(id)>=0:
			draw_texture_rect_region(FX,Rect2(c-Vector2(64,-8),CELL*4),Rect2(Vector2(frame(id)*CELL.x,0),CELL))
