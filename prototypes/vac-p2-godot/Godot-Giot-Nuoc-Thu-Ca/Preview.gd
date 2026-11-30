extends Node2D
const FIXTURE := "res://fixtures/harvest.json"
const SPLASH := preload("res://asset/splash-strip.png")
const FISH := preload("res://fixtures/AQUA_01_1.png")
const GRASS := preload("res://fixtures/tile_grass_xuan.png")
const STEP := 1.0/14.0
const FRAMES := 8
const STATIC_FRAME := 3
const CENTERS := [Vector2(228,186),Vector2(513,186)]
var fixture: Dictionary
var active := [-1.0,-1.0]
var occupied := [true,true]
var seen := {}
var index := 0
var headline := "Chưa thu cá. Bấm bước tiếp theo để chạy biên nhận."
var automatic := true
var reduced_motion := false

func _ready() -> void:
	texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	load_case(0)
	var title := Label.new()
	title.position=Vector2(32,16)
	title.text="VAC ONLINE   /   GIỌT NƯỚC KHI THU CÁ"
	title.add_theme_font_size_override("font_size",23)
	add_child(title)
	var motion := CheckButton.new()
	motion.text="Giảm chuyển động"
	motion.position=Vector2(32,78)
	motion.custom_minimum_size=Vector2(216,38)
	motion.toggled.connect(_set_reduced_motion)
	add_child(motion)
	var controls := ["Bước tiếp theo","Nạp lại ảnh chụp","Đổi hai vị trí"]
	for i in range(3):
		var b := Button.new()
		b.text=controls[i]
		b.position=Vector2(32+232*i,316)
		b.custom_minimum_size=Vector2(210,43)
		add_child(b)
		if i==0: b.pressed.connect(next_step)
		elif i==1: b.pressed.connect(func(): restore_state(fixture.loaded))
		else: b.pressed.connect(func(): load_case(1 if fixture.ids[0]=="P25_8" else 0))
func load_case(which: int) -> void:
	fixture=JSON.parse_string(FileAccess.get_file_as_string(FIXTURE))[which]
	seen.clear()
	index=0
	active=[-1.0,-1.0]
	occupied=fixture.initial.duplicate()
	headline="Hai ô ao độc lập. Không có hiệu ứng khi chưa thu."
	queue_redraw()
func restore_state(snapshot: Array) -> void:
	occupied=snapshot.duplicate()
	active=[-1.0,-1.0]
	headline="Mở lại ảnh chụp: chỉ hiện cá còn lại, không phát hiệu ứng cũ."
	queue_redraw()
func next_step() -> void:
	if index>=fixture.receipts.size():
		load_case(0)
		return
	var r: Dictionary=fixture.receipts[index]
	index+=1
	headline="Biên nhận %s: %s  •  %s" % [r.serial,r.tileId,"Thu thành công" if r.ok else "Không thu được"]
	accept(r)
	queue_redraw()
func accept(r: Dictionary) -> bool:
	var slot: int=fixture.ids.find(r.get("tileId"))
	var serial: int=int(r.get("serial",0))
	if slot<0 or serial<=0 or seen.has(serial) or r.get("kind")!="FISH_HARVEST":
		return false
	seen[serial]=true
	if not r.get("ok",false) or int(r.get("qty",0))<=0:
		return false
	occupied[slot]=r.get("occupied",false)
	active[slot]=0.0
	queue_redraw()
	return true
func _set_reduced_motion(enabled: bool) -> void:
	reduced_motion=enabled
	queue_redraw()
func frame(slot:int) -> int:
	if active[slot]<0: return -1
	if reduced_motion: return STATIC_FRAME
	return mini(FRAMES-1,int(floor(active[slot]/STEP)))
func tick(delta:float) -> void:
	for i in range(active.size()):
		if active[i]>=0:
			active[i]+=delta
			if active[i]>=FRAMES*STEP:
				active[i]=-1.0
	queue_redraw()
func _process(delta:float) -> void:
	if automatic and (active[0]>=0 or active[1]>=0):tick(delta)
func _draw() -> void:
	if fixture.is_empty():return
	var font := ThemeDB.fallback_font
	draw_string(font,Vector2(32,71),headline,HORIZONTAL_ALIGNMENT_LEFT,-1,18,Color("#e0c79a"))
	for i in range(2):
		var c:Vector2=CENTERS[i]
		var box:=Rect2(c-Vector2(114,69),Vector2(228,145))
		draw_rect(box,Color("#2e8b8d"))
		draw_rect(Rect2(box.position+Vector2(10,12),box.size-Vector2(20,24)),Color("#1d5f6e"))
		draw_texture_rect(GRASS,Rect2(c-Vector2(114,72),Vector2(228,15)),false)
		draw_line(c-Vector2(94,5),c+Vector2(94,-5),Color("#2ec4b6"),2)
		if occupied[i]:
			draw_texture_rect(FISH,Rect2(c-Vector2(48,51),Vector2(96,96)),false)
		var j:=frame(i)
		if j>=0:
			draw_texture_rect_region(SPLASH,Rect2(c-Vector2(36,35),Vector2(72,48)),Rect2(j*18,0,18,12))
		draw_string(font,c+Vector2(-104,104),"Ô %s" % fixture.ids[i],HORIZONTAL_ALIGNMENT_LEFT,-1,17,Color("#f3e3c3"))
