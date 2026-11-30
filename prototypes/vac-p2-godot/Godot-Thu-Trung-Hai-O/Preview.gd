extends Node2D
const ATLAS=preload("res://asset/egg-pickup.png")
const HEN=preload("res://fixtures/ANI_01_0.png")
const COOP=preload("res://fixtures/coop_1.png")
const FRAME:=0.09
const FRAME_COUNT:=8
var board_size := 2
var cases:Array=[]
var lane:=0
var index:=0
var current:Dictionary={}
var seen:Dictionary={}
var active:Dictionary={}
var count:=0
var reduced:=false
var title:Label
var status:Label
var take_button:Button
var load_button:Button
var switch_button:Button
var motion_button:CheckButton

func _ready()->void:
	texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	cases=JSON.parse_string(FileAccess.get_file_as_string("res://fixtures/eggs.json"))
	title=label("VAC ONLINE · MỘT LƯỢT THU, HAI Ô CHUỒNG",Vector2(29,24),24)
	status=label("",Vector2(29,344),18)
	take_button=button("Bước tiếp theo",Vector2(29,398),_step)
	load_button=button("Nạp ảnh mốc này",Vector2(196,398),_load)
	switch_button=button("Đảo ô thu trước",Vector2(363,398),_switch)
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

func _step()->void:
	var rows:Array=cases[lane].rows
	if index+1>=rows.size():return
	index+=1
	_apply(rows[index],str(rows[index].key).ends_with("_reload"))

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

func accepted_slots(r:Dictionary)->Array[int]:
	var slots:Array[int]=[]
	var ids:Array=r.targetIds
	var flags:Array=r.results
	var board:Array=r.board
	if ids.size()!=flags.size() or board.size()!=board_size:return []
	for i in range(flags.size()):
		if flags[i] is not bool:return []
		if not flags[i]:continue
		var slot := -1
		for candidate in board.size():
			if ids[i] == board[candidate].id:
				slot = candidate
				break
		if slot<0 or slots.has(slot):return []
		slots.append(slot)
	var award := int(r.after) - int(r.before)
	if r.get("qty") != null:
		return slots if slots.size() == 1 and award > 0 and award == int(r.qty) else []
	if slots.size()!=award:return []
	return slots

func _apply(r:Dictionary,reopened:bool=false)->void:
	current=r
	active.clear()
	if not reopened:
		for slot in accepted_slots(r):
			var receipt_id:String="%d:%d:%s" % [lane,int(r.at),r.board[slot].id]
			if seen.has(receipt_id):continue
			active[slot]=0.0
			seen[receipt_id]=true
			count+=1
	var note:="Nạp lại mẫu" if reopened else (
		"Đã thu %d ô" % active.size() if not active.is_empty() else (
		"Không có lượt thu mới" if not r.results.is_empty() else "Đọc trạng thái ô"))
	status.text=note+" · Trứng trong kho: %d" % int(r.after)
	take_button.disabled=index+1>=cases[lane].rows.size()
	queue_redraw()

func frame(slot:int)->int:
	if not active.has(slot):return -1
	return 3 if reduced else mini(int(float(active[slot])/FRAME),FRAME_COUNT-1)

func advance(dt:float)->void:
	if active.is_empty():return
	for slot in active.keys():
		active[slot]=float(active[slot])+maxf(0.0,dt)
		if active[slot]>=FRAME*FRAME_COUNT:active.erase(slot)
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
		draw_string(f,Vector2(x+15,114),"Ô %d" % (i+1),HORIZONTAL_ALIGNMENT_LEFT,-1,19,Color("#fff8eb"))
		draw_texture_rect(COOP,Rect2(x+106,122,122,122),false)
		if row.stocked:draw_texture_rect(HEN,Rect2(x+126,184,52,52),false)
		draw_string(f,Vector2(x+15,280),("Ô trống" if not row.stocked else ("Có thể thu" if row.mature else "Chờ lứa kế")),HORIZONTAL_ALIGNMENT_LEFT,-1,19,Color("#f3e3c3"))
		var a:=frame(i)
		if a>=0:
			draw_texture_rect_region(ATLAS,Rect2(x+205,176,50,50),Rect2(a*24,0,24,24))
			draw_string(f,Vector2(x+168,280),"+1 trứng",HORIZONTAL_ALIGNMENT_LEFT,-1,18,Color("#fff3b0"))
