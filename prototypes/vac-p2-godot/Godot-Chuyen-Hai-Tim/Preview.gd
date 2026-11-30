extends Node2D
const ATLAS=preload("res://asset/story-scroll.png")
const PORTRAITS=[preload("res://fixtures/npc_bacbay_idle_0.png"),preload("res://fixtures/npc_cohuong_idle_0.png")]
const FRAME_STEP := 0.09
const FRAMES := 8
const NAMES := ["Bác Bảy","Cô Hương"]
var routes:Array=[]
var route:=0
var index:=0
var current:Dictionary={}
var shown:=false
var presented:=false
var opens:=0
var age:=0.0
var reduce:=false
var mode_label:Label
var status_label:Label
var story_label:Label
var next_button:Button
var return_button:Button
var switch_button:Button
var motion_button:CheckButton

func _ready() -> void:
	texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	routes=JSON.parse_string(FileAccess.get_file_as_string("res://fixtures/story.json"))
	add_label("VAC ONLINE · CHUYỆN HAI TIM",Vector2(30,24),24)
	mode_label=add_label("",Vector2(30,83),20)
	status_label=add_label("",Vector2(30,132),17)
	story_label=add_label("",Vector2(41,247),19)
	story_label.size=Vector2(676,106)
	story_label.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	next_button=add_button("Bước tiếp theo",Vector2(30,397),_next)
	return_button=add_button("Nạp ảnh hiện tại",Vector2(207,397),_return)
	switch_button=add_button("Đổi thứ tự / NPC",Vector2(394,397),_switch)
	motion_button=CheckButton.new()
	motion_button.position=Vector2(30,435)
	motion_button.text="Giảm chuyển động"
	motion_button.toggled.connect(_motion)
	add_child(motion_button)
	_apply(routes[route].state[0])

func add_label(title:String,p:Vector2,point:int) -> Label:
	var label:=Label.new()
	label.text=title
	label.position=p
	label.add_theme_font_size_override("font_size",point)
	add_child(label)
	return label

func add_button(title:String,p:Vector2,handler:Callable) -> Button:
	var b:=Button.new()
	b.text=title
	b.position=p
	b.pressed.connect(handler)
	add_child(b)
	return b

func _next() -> void:
	if index+1>=routes[route].state.size():return
	index+=1
	_apply(routes[route].state[index])

func _return() -> void:
	_apply(current.duplicate(true),true)

func _switch() -> void:
	route=(route+1)%routes.size()
	index=0
	presented=false
	_apply(routes[route].state[0])

func _motion(enabled:bool) -> void:
	reduce=enabled
	queue_redraw()

func _apply(receipt:Dictionary,restored:bool=false) -> void:
	current=receipt
	shown=not restored and receipt.action=="TALK" and receipt.ok==true and receipt.opened==true and receipt.seen==true and receipt.story is String and not presented
	age=0.0
	if shown:
		presented=true
		opens+=1
	story_label.text=(receipt.story as String) if shown else ""
	mode_label.text="%s · %s" % [NAMES[route >> 1],("Tặng trước" if routes[route].order=="gift-first" else "Nói trước")]
	var message:="Chưa đủ 2 tim"
	if shown:message="Cảnh mở từ lời trò chuyện vừa rồi"
	elif receipt.seen==true:message="Cảnh đã xem · không mở lại"
	elif receipt.crossed==true:message=("Đủ 2 tim · chờ lời chào đầu ngày sau" if receipt.talkUsed==true else "Đủ 2 tim · lời trò chuyện đầu ngày có thể mở cảnh")
	status_label.text="%d điểm · %s" % [receipt.points,message]
	next_button.disabled=index+1>=routes[route].state.size()
	queue_redraw()

func frame() -> int:
	if not shown or age>=FRAME_STEP*FRAMES:return -1
	return 3 if reduce else mini(int(age/FRAME_STEP),FRAMES-1)

func advance(dt:float) -> void:
	if frame()<0:return
	age+=maxf(0.0,dt)
	queue_redraw()

func _process(dt:float) -> void:
	advance(dt)

func _draw() -> void:
	draw_rect(Rect2(29,180,700,192),Color("#4a2c17"))
	draw_texture_rect(PORTRAITS[route >> 1],Rect2(649,63,56,74),false)
	draw_string(ThemeDB.fallback_font,Vector2(43,212),("Cảnh đang mở" if shown else "Nhật ký cảnh"),HORIZONTAL_ALIGNMENT_LEFT,-1,20,Color("#fff8eb"))
	var f:=frame()
	if f>=0:
		draw_texture_rect_region(ATLAS,Rect2(632,192,48,48),Rect2(f*24,0,24,24))
