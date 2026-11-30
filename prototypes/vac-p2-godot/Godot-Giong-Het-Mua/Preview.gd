extends Node2D
const ATLAS=preload("res://asset/seed-warning.png")
const SPRITES={"CROP_01":preload("res://fixtures/CROP_01_3.png"),"CROP_03":preload("res://fixtures/CROP_03_3.png"),"CROP_04":preload("res://fixtures/CROP_04_3.png")}
const SPROUT=preload("res://fixtures/CROP_01_0.png")
const STEP:=0.09
const FRAMES:=8
var cases:Array=[]
var case_index:=0
var index:=0
var current:Dictionary={}
var choice:="CROP_03"
var warned:=false
var shown:=false
var age:=0.0
var reduced:=false
var warnings:=0
var title:Label
var status:Label
var calendar_button:Button
var sow_button:Button
var pick_button:Button
var load_button:Button
var switch_button:Button
var motion_button:CheckButton

func _ready()->void:
	texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	cases=JSON.parse_string(FileAccess.get_file_as_string("res://fixtures/seeds.json"))
	label("VAC ONLINE · GIỐNG HẾT MÙA",Vector2(29,24),25)
	title=label("",Vector2(29,83),20)
	status=label("",Vector2(29,332),19)
	calendar_button=button("Bước tiếp theo",Vector2(30,396),_step.bind("clock"))
	sow_button=button("Thử gieo giống đã chọn",Vector2(179,396),_step.bind("sow"))
	pick_button=button("Chọn Lúa",Vector2(388,396),_step.bind("pick"))
	load_button=button("Nạp mẫu",Vector2(501,396),_load)
	switch_button=button("Đổi giống",Vector2(610,396),_switch)
	motion_button=CheckButton.new()
	motion_button.text="Giảm chuyển động"
	motion_button.position=Vector2(30,433)
	motion_button.toggled.connect(_motion)
	add_child(motion_button)
	_start_case()

func label(value:String,p:Vector2,size:int)->Label:
	var l:=Label.new()
	l.text=value
	l.position=p
	l.add_theme_font_size_override("font_size",size)
	add_child(l)
	return l

func button(value:String,p:Vector2,handler:Callable)->Button:
	var b:=Button.new()
	b.text=value
	b.position=p
	b.pressed.connect(handler)
	add_child(b)
	return b

func _future()->Dictionary:
	var rows:Array=cases[case_index].rows
	return rows[index+1] if index+1<rows.size() else {}

func _step(by:String)->void:
	var r:=_future()
	if r.is_empty() or r.button!=by:return
	if by=="sow" and r.requested!=choice:return
	index+=1
	_apply(r)

func _load()->void:
	_apply(current.duplicate(true),true)

func _switch()->void:
	case_index=(case_index+1)%cases.size()
	_start_case()

func _start_case()->void:
	index=0
	warned=false
	choice=cases[case_index].id
	_apply(cases[case_index].rows[0])

func _motion(value:bool)->void:
	reduced=value
	queue_redraw()

func _apply(r:Dictionary,reopened:bool=false)->void:
	current=r
	if r.button=="pick":choice=r.selected
	age=0.0
	shown=not reopened and r.button=="sow" and r.ok==false and r.outsideDue==true and r.requested==choice and not warned
	if shown:
		warned=true
		warnings+=1
	status.text=("Nạp mẫu · không phát lại" if reopened else (
		"Hết mùa · chưa gieo, không trừ vàng" if shown else (
		"Đã gieo Lúa trên đúng ô" if r.button=="sow" and r.ok==true else (
		"Giữ giống đã chọn · cần lựa chọn mới" if not r.selectedOk else "Chưa gửi thao tác gieo"))))
	title.text="Mùa %s · Vàng: %d" % [("Xuân" if r.season=="XUAN" else "Hạ"),r.gold]
	var f:=_future()
	calendar_button.disabled=f.is_empty() or f.button!="clock"
	sow_button.disabled=f.is_empty() or f.button!="sow"
	pick_button.disabled=f.is_empty() or f.button!="pick"
	queue_redraw()

func frame()->int:
	if not shown or age>=STEP*FRAMES:return -1
	return 3 if reduced else mini(int(age/STEP),FRAMES-1)

func advance(dt:float)->void:
	if frame()<0:return
	age+=maxf(0.0,dt)
	queue_redraw()

func _process(dt:float)->void:
	advance(dt)

func _draw()->void:
	if current.is_empty():return
	var f:=ThemeDB.fallback_font
	draw_rect(Rect2(30,128,395,170),Color("#4a2c17"))
	draw_rect(Rect2(445,128,286,170),Color("#4a2c17"))
	draw_texture_rect(SPRITES[choice],Rect2(46,160,88,88),false)
	draw_string(f,Vector2(139,186),("Lúa" if choice=="CROP_01" else cases[case_index].name),HORIZONTAL_ALIGNMENT_LEFT,-1,20,Color("#fff8eb"))
	draw_string(f,Vector2(139,222),("Đang được chọn" if current.selectedOk else "Đã chọn · hết mùa"),HORIZONTAL_ALIGNMENT_LEFT,-1,16,Color("#fff3b0"))
	draw_string(f,Vector2(460,181),("Đã gieo Lúa" if current.planted=="CROP_01" else "Ô đang trống"),HORIZONTAL_ALIGNMENT_LEFT,-1,20,Color("#f3e3c3"))
	if current.planted=="CROP_01":draw_texture_rect(SPROUT,Rect2(471,201,49,49),false)
	var i:=frame()
	if i>=0:draw_texture_rect_region(ATLAS,Rect2(563,191,50,50),Rect2(i*24,0,24,24))
