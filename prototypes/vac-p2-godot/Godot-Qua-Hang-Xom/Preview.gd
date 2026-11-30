extends Node2D

const PORTRAITS = [preload("res://fixtures/npc_bacbay_idle_0.png"), preload("res://fixtures/npc_cohuong_idle_0.png")]
const GRASS = preload("res://fixtures/tile_grass_xuan.png")
const ATLAS = preload("res://asset/gift-heart-atlas.png")
const FRAME_STEP := 0.09
const FRAME_COUNT := 8
const STATIC_FRAME := 2
const LABELS := ["Kho chưa có quà", "Đã thu hoạch, chưa tặng", "Đã nhận quà yêu thích", "Đã tặng hôm nay", "Mở lại bản lưu", "Đã nhận quà ngày mới", "Mở lại ngày mới"]
const NAMES := ["Bác Bảy · Lúa", "Cô Hương · Rau Muống"]
var cases: Array = []
var case_index := 0
var state_index := 0
var current: Dictionary = {}
var cue := false
var age := 0.0
var reduced := false
var cue_starts := 0
var latest_cued_day_by_npc: Dictionary = {}
var step_button: Button
var restore_button: Button
var target_button: Button
var reduce_button: CheckButton
var caption: Label

func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	cases = JSON.parse_string(FileAccess.get_file_as_string("res://fixtures/gifts.json"))
	var title := Label.new()
	title.text = "VAC ONLINE · QUÀ HÀNG XÓM"
	title.position = Vector2(30,22)
	title.add_theme_font_size_override("font_size",25)
	add_child(title)
	caption = Label.new()
	caption.position = Vector2(30,336)
	caption.add_theme_font_size_override("font_size",18)
	add_child(caption)
	step_button = button("Bước tiếp theo",Vector2(30,396),_next)
	restore_button = button("Nạp ảnh hiện tại",Vector2(200,396),_restore)
	target_button = button("Đổi hàng xóm",Vector2(380,396),_switch)
	reduce_button = CheckButton.new()
	reduce_button.text = "Giảm chuyển động"
	reduce_button.position = Vector2(30,435)
	reduce_button.toggled.connect(_reduce)
	add_child(reduce_button)
	_apply(cases[0].states[0])

func button(title:String, pos:Vector2, handler:Callable) -> Button:
	var b := Button.new()
	b.text = title
	b.position = pos
	b.pressed.connect(handler)
	add_child(b)
	return b

func _next() -> void:
	if state_index+1>=cases[case_index].states.size():
		return
	state_index += 1
	_apply(cases[case_index].states[state_index])

func _switch() -> void:
	case_index = (case_index+1)%cases.size()
	state_index = 0
	_apply(cases[case_index].states[0])

func _reduce(on:bool) -> void:
	reduced = on
	queue_redraw()

func _restore() -> void:
	# Persisted points and known likes are not a fresh dispatcher receipt.
	_apply(current.duplicate(true), true)

func _apply(receipt:Dictionary, restored:bool=false) -> void:
	current = receipt
	# Rewinding the preview selector re-reads fixture history, not new gifts.
	# The plan allows one effective gift per NPC/day; this is presentation state only.
	var npc := String(receipt.npc)
	var day := int(receipt.day)
	var latest_day := int(latest_cued_day_by_npc.get(npc, -1))
	cue = not restored and receipt.action=="GIFT" and receipt.ok==true and receipt.liked==true and receipt.gain>0 and day>latest_day
	age = 0.0
	if cue:
		latest_cued_day_by_npc[npc] = day
		cue_starts += 1
	caption.text = "%s · Kho: %d · Điểm: %d" % [("Mở lại bản lưu" if restored else LABELS[state_index]),receipt.stock,receipt.points]
	step_button.disabled = state_index+1>=cases[case_index].states.size()
	queue_redraw()

func cue_frame() -> int:
	if not cue: return -1
	return STATIC_FRAME if reduced else mini(int(age/FRAME_STEP),FRAME_COUNT-1)

func advance(dt:float) -> void:
	if not cue: return
	age += maxf(0.0,dt)
	if age>=FRAME_STEP*FRAME_COUNT:
		cue=false
	queue_redraw()

func _process(delta:float) -> void:
	advance(delta)

func _draw() -> void:
	draw_rect(Rect2(28,73,644,244),Color("#4a2c17"))
	for row in range(2):
		for col in range(16):
			draw_texture_rect(GRASS,Rect2(94+col*32,224+row*32,32,32),false)
	draw_texture_rect(PORTRAITS[case_index],Rect2(294,124,112,148),false)
	var f := cue_frame()
	if f>=0:
		draw_texture_rect_region(ATLAS,Rect2(330,84,40,52),Rect2(f*20,0,20,26))
	draw_string(ThemeDB.fallback_font,Vector2(46,107),NAMES[case_index],HORIZONTAL_ALIGNMENT_LEFT,-1,20,Color("#fff8eb"))
