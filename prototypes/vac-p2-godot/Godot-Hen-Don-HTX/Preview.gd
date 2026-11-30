extends Node2D
const ATLAS=preload("res://asset/hourglass.png")
const RICE=preload("res://fixtures/CROP_01_3.png")
const STEP:=0.12
const FRAME_COUNT:=8
const ACTION:="REFRESH_ORDERS"
var cases:Array=[]
var case_index:=0
var step_index:=0
var current:Dictionary={}
var age:=0.0
var reduced:=false
var next_button:Button
var refresh_button:Button
var switch_button:Button
var load_button:Button
var motion_button:CheckButton
var status:Label

func _ready()->void:
	texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	cases=JSON.parse_string(FileAccess.get_file_as_string("res://fixtures/clocks.json"))
	var title:=Label.new()
	title.text="VAC ONLINE · HẸN ĐƠN HTX"
	title.position=Vector2(30,24)
	title.add_theme_font_size_override("font_size",24)
	add_child(title)
	status=Label.new()
	status.position=Vector2(30,347)
	status.add_theme_font_size_override("font_size",18)
	add_child(status)
	next_button=button("Bước tiếp theo",Vector2(30,398),_step.bind(false))
	refresh_button=button("Làm mới bảng",Vector2(196,398),_step.bind(true))
	load_button=button("Nạp lại mẫu",Vector2(364,398),_load)
	switch_button=button("Đổi ô thứ nhất",Vector2(503,398),_switch)
	motion_button=CheckButton.new()
	motion_button.text="Giảm chuyển động"
	motion_button.position=Vector2(30,435)
	motion_button.toggled.connect(_motion)
	add_child(motion_button)
	_apply(cases[0].rows[0])

func button(text:String,p:Vector2,handler:Callable)->Button:
	var b:=Button.new()
	b.text=text
	b.position=p
	b.pressed.connect(handler)
	add_child(b)
	return b

func _motion(value:bool)->void:
	reduced=value
	queue_redraw()

func _future()->Dictionary:
	var rows:Array=cases[case_index].rows
	return rows[step_index+1] if step_index+1<rows.size() else {}

func _step(refresh:bool)->void:
	var row:=_future()
	if row.is_empty() or refresh!=(row.action==ACTION):return
	step_index+=1
	_apply(row)

func _load()->void:
	_apply(current.duplicate(true),true)

func _switch()->void:
	case_index=(case_index+1)%cases.size()
	step_index=0
	_apply(cases[case_index].rows[0])

func _apply(r:Dictionary,reopened:bool=false)->void:
	current=r
	age=0.0
	var future:=_future()
	var wants_refresh:bool=not future.is_empty() and future.action==ACTION
	refresh_button.disabled=not wants_refresh
	next_button.disabled=future.is_empty() or wants_refresh
	status.text=("Đã mở bản lưu mẫu · giữ đúng hạn" if reopened else (
		"Đã lấy đơn mới" if r.action==ACTION and r.ok==true else
		"Chưa có đơn mới · không đổi hạn" if r.action==ACTION else
		"Giờ mẫu: %s" % mmss(ceili(float(r.at)/1000.0))))
	queue_redraw()

static func mmss(seconds:int)->String:
	return "%02d:%02d" % [seconds/60,seconds%60]

func remaining(slot:int)->int:
	var r:Dictionary=current.board[slot]
	if r.id!=null:return -1
	return maxi(0,ceili(float(r.due-current.at)/1000.0))

func row_text(slot:int)->String:
	var r:Dictionary=current.board[slot]
	var left:=remaining(slot)
	if left<0:return "Phiếu #%d" % r.id
	if left==0:return "Có thể làm mới"
	return "Còn "+mmss(left)

func frame(slot:int)->int:
	if remaining(slot)<=0:return -1
	return 3 if reduced else int(age/STEP)%FRAME_COUNT

func advance(dt:float)->void:
	age=fposmod(age+maxf(0.0,dt),STEP*FRAME_COUNT)
	queue_redraw()

func _process(dt:float)->void:
	advance(dt)

func _draw()->void:
	if current.is_empty():return
	var font:=ThemeDB.fallback_font
	for i in range(current.board.size()):
		var x:float=30.0+237.0*float(i)
		draw_rect(Rect2(x,84,221,237),Color("#4a2c17"))
		draw_string(font,Vector2(x+14,118),"Ô %d" % (i+1),HORIZONTAL_ALIGNMENT_LEFT,-1,21,Color("#fff8eb"))
		draw_string(font,Vector2(x+14,164),row_text(i),HORIZONTAL_ALIGNMENT_LEFT,-1,20,Color("#fff3b0"))
		var f:=frame(i)
		if f>=0:draw_texture_rect_region(ATLAS,Rect2(x+84,199,52,57),Rect2(20*f,0,20,22))
		elif remaining(i)<0:draw_texture_rect(RICE,Rect2(x+68,193,80,80),false)
