extends Node2D
const ATLAS=preload("res://asset/egg-pickup.png")
const HEN=preload("res://fixtures/ANI_01_0.png")
const COOP=preload("res://fixtures/coop_1.png")
const FRAME:=0.09
const FRAME_COUNT:=8
var cases:Array=[]
var lane:=0
var index:=0
var current:Dictionary={}
var seen:Dictionary={}
var active_slot:=-1
var count:=0
var reduced:=false
var age:=0.0
var status:Label
var next_button:Button
var take_button:Button
var load_button:Button
var switch_button:Button
var motion_button:CheckButton

func _ready()->void:
	texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	cases=JSON.parse_string(FileAccess.get_file_as_string("res://fixtures/eggs.json"))
	label("VAC ONLINE · THU TRỨNG ĐÚNG Ô",Vector2(29,24),24)
	status=label("",Vector2(29,344),18)
	next_button=button("Bước tiếp theo",Vector2(29,398),_step.bind(false))
	take_button=button("Thu trứng ô chọn",Vector2(187,398),_step.bind(true))
	load_button=button("Nạp mẫu",Vector2(360,398),_load)
	switch_button=button("Đổi ô chọn",Vector2(474,398),_switch)
	motion_button=CheckButton.new()
	motion_button.position=Vector2(29,432)
	motion_button.text="Giảm chuyển động"
	motion_button.toggled.connect(_motion)
	add_child(motion_button)
	_apply(cases[lane].rows[0])

func label(t:String,p:Vector2,n:int)->Label:
	var l:=Label.new()
	l.position=p
	l.text=t
	l.add_theme_font_size_override("font_size",n)
	add_child(l)
	return l

func button(t:String,p:Vector2,signal_call:Callable)->Button:
	var b:=Button.new()
	b.text=t
	b.position=p
	b.pressed.connect(signal_call)
	add_child(b)
	return b

func _future()->Dictionary:
	var rows:Array=cases[lane].rows
	return rows[index+1] if index+1<rows.size() else {}

func _step(take:bool)->void:
	var next:=_future()
	if next.is_empty() or take!=(next.action=="HARVEST"):return
	index+=1
	_apply(next)

func _load()->void:
	_apply(current.duplicate(true),true)

func _switch()->void:
	lane=(lane+1)%cases.size()
	index=0
	seen.clear()
	_apply(cases[lane].rows[0])

func _motion(v:bool)->void:
	reduced=v
	queue_redraw()

func _apply(r:Dictionary,reopened:bool=false)->void:
	current=r
	age=0.0
	active_slot=-1
	var slot:=int(cases[lane].pick)
	var same_slot:bool=r.receiptTarget==r.board[slot].id and r.pick==slot
	var receipt_id:String="%s:%d" % [r.receiptTarget,r.at]
	if not reopened and r.action=="HARVEST" and r.ok==true and r.qty>0 and same_slot and not seen.has(receipt_id):
		active_slot=slot
		seen[receipt_id]=true
		count+=1
	status.text=("Nạp lại mẫu" if reopened else (
		"Đã thu trên ô chọn" if active_slot>=0 else (
		"Chưa thu được trứng" if r.action=="HARVEST" and r.ok==false else "Đọc trạng thái ô"))) + " · Trứng trong kho: %d" % r.after
	var f:=_future()
	var taking:bool=not f.is_empty() and f.action=="HARVEST"
	take_button.disabled=not taking
	next_button.disabled=f.is_empty() or taking
	queue_redraw()

func frame(slot:int)->int:
	if active_slot<0 or slot!=active_slot or age>=FRAME*FRAME_COUNT:return -1
	return 3 if reduced else mini(int(age/FRAME),FRAME_COUNT-1)

func advance(dt:float)->void:
	if active_slot<0:return
	age+=maxf(0.0,dt)
	if age>=FRAME*FRAME_COUNT:active_slot=-1
	queue_redraw()

func _process(dt:float)->void:
	advance(dt)

func _draw()->void:
	if current.is_empty():return
	var f:=ThemeDB.fallback_font
	for i in range(2):
		var x:float=29.0+352.0*float(i)
		var row:Dictionary=current.board[i]
		draw_rect(Rect2(x,86,338,231),Color("#4a2c17"))
		draw_string(f,Vector2(x+15,114),("Ô chọn" if i==cases[lane].pick else "Ô bên cạnh"),HORIZONTAL_ALIGNMENT_LEFT,-1,19,Color("#fff8eb"))
		draw_texture_rect(COOP,Rect2(x+106,122,122,122),false)
		if row.stocked:draw_texture_rect(HEN,Rect2(x+126,184,52,52),false)
		draw_string(f,Vector2(x+15,280),("Ô trống" if not row.stocked else ("Có thể thu" if row.mature else "Chờ lứa kế")),HORIZONTAL_ALIGNMENT_LEFT,-1,19,Color("#f3e3c3"))
		var a:=frame(i)
		if a>=0:
			draw_texture_rect_region(ATLAS,Rect2(x+205,176,50,50),Rect2(a*24,0,24,24))
			draw_string(f,Vector2(x+168,280),"+%d trứng" % current.qty,HORIZONTAL_ALIGNMENT_LEFT,-1,18,Color("#fff3b0"))
