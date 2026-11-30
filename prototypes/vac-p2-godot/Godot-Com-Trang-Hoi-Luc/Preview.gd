extends Node2D
const ATLAS=preload("res://asset/stamina-rise.png")
const BOWL=preload("res://fixtures/PROD_01.png")
const STEP:=0.09
const FRAMES:=8
const TITLES:=["Miền Bắc · Ăn ngay trước nhịp hồi","Miền Trung · Nhịp hồi vừa làm đầy","Miền Trung · Vẫn còn thiếu thể lực"]
var cases:Array=[]
var route:=0
var index:=0
var current:Dictionary={}
var shown:=false
var presented:=false
var opens:=0
var age:=0.0
var reduced:=false
var status:Label
var mode:Label
var next_button:Button
var eat_button:Button
var load_button:Button
var switch_button:Button
var motion_button:CheckButton

func _ready()->void:
	texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	cases=JSON.parse_string(FileAccess.get_file_as_string("res://fixtures/meals.json"))
	label("VAC ONLINE · CƠM TRẮNG HỒI LỰC",Vector2(30,25),24)
	mode=label("",Vector2(30,79),19)
	status=label("",Vector2(30,345),19)
	next_button=button("Bước tiếp theo",Vector2(30,399),_step.bind(false))
	eat_button=button("Dùng Cơm Trắng",Vector2(186,399),_step.bind(true))
	load_button=button("Nạp mẫu",Vector2(370,399),_load)
	switch_button=button("Đổi tình huống",Vector2(492,399),_switch)
	motion_button=CheckButton.new()
	motion_button.text="Giảm chuyển động"
	motion_button.position=Vector2(30,433)
	motion_button.toggled.connect(_motion)
	add_child(motion_button)
	_apply(cases[route].rows[0])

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

func _motion(on:bool)->void:
	reduced=on
	queue_redraw()

func _future()->Dictionary:
	var rows:Array=cases[route].rows
	return rows[index+1] if index+1<rows.size() else {}

func _step(eat:bool)->void:
	var r:=_future()
	if r.is_empty() or eat!=(r.action=="EAT"):return
	index+=1
	_apply(r)

func _load()->void:
	_apply(current.duplicate(true),true)

func _switch()->void:
	route=(route+1)%cases.size()
	index=0
	presented=false
	_apply(cases[route].rows[0])

func _apply(r:Dictionary,reopened:bool=false)->void:
	current=r
	age=0.0
	shown=not reopened and r.action=="EAT" and r.ok==true and r.delta>0 and r.meal==r.beforeMeal-1 and not presented
	if shown:
		presented=true
		opens+=1
	mode.text=TITLES[route]
	status.text=("Mở lại mẫu · không phát hiệu ứng" if reopened else (
		"Đã dùng Cơm Trắng" if shown else (
		"Thể lực đã đầy · Cơm vẫn trong kho" if r.action=="EAT" and r.meal>0 else (
		"Kho không còn Cơm Trắng" if r.action=="EAT" and r.meal==0 else "Đọc trạng thái bản lưu"))))
	var f:=_future()
	var has_eat:bool=not f.is_empty() and f.action=="EAT"
	next_button.disabled=f.is_empty() or has_eat
	eat_button.disabled=not has_eat
	queue_redraw()

func frame()->int:
	if not shown or age>=STEP*FRAMES:return -1
	return 3 if reduced else mini(int(age/STEP),FRAMES-1)

func amount()->int:
	return int(current.delta) if frame()>=0 else 0

func advance(dt:float)->void:
	if frame()<0:return
	age+=maxf(0.0,dt)
	queue_redraw()

func _process(dt:float)->void:
	advance(dt)

func _draw()->void:
	if current.is_empty():return
	var f:=ThemeDB.fallback_font
	draw_rect(Rect2(29,117,701,202),Color("#4a2c17"))
	draw_texture_rect(BOWL,Rect2(45,150,115,115),false)
	draw_string(f,Vector2(177,198),"Thể lực: %d / %d" % [current.hp,current.max],HORIZONTAL_ALIGNMENT_LEFT,-1,25,Color("#fff8eb"))
	draw_string(f,Vector2(177,263),"Cơm Trắng trong kho: %d" % current.meal,HORIZONTAL_ALIGNMENT_LEFT,-1,22,Color("#f3e3c3"))
	draw_rect(Rect2(177,217,424,15),Color("#2a180c"))
	draw_rect(Rect2(177,217,424*clampf(float(current.hp)/float(current.max),0,1),15),Color("#ffd166"))
	if frame()>=0:
		draw_texture_rect_region(ATLAS,Rect2(604,139,48,48),Rect2(frame()*24,0,24,24))
		draw_string(f,Vector2(637,198),"+%d" % amount(),HORIZONTAL_ALIGNMENT_LEFT,-1,24,Color("#fff3b0"))
