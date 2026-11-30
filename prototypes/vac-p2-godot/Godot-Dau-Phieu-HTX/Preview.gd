extends Node2D
const RICE = preload("./fixtures/CROP_01_3.png")
const GREENS = preload("./fixtures/CROP_02_3.png")
const ATLAS = preload("./asset/stamp-atlas.png")
const FRAME_STEP := 0.075
const FRAME_COUNT := 8
const TEXT := ["Mở bảng HTX", "Thiếu hàng, chưa giao", "Thu hoạch, đã đủ hàng", "Giao thành công, đã có phiếu thay", "Nạp lại kho và phiếu mới"]
var cases: Array = []
var route := 0
var index := 0
var current: Dictionary = {}
var seen := {}
var active_slot := -1
var stamped_id := -1
var age := 0.0
var reduce := false
var starts := 0
var next_button: Button
var load_button: Button
var switch_button: Button
var motion_button: CheckButton
var title: Label
var caption: Label
var receipt_line: Label

func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var fixtures := RICE.resource_path.get_base_dir()
	cases = JSON.parse_string(FileAccess.get_file_as_string(fixtures.path_join("orders.json")))
	title = Label.new()
	title.text = "VAC ONLINE · DẤU PHIẾU HTX"
	title.position = Vector2(30,22)
	title.add_theme_font_size_override("font_size",25)
	add_child(title)
	caption = Label.new()
	caption.position = Vector2(30,340)
	caption.add_theme_font_size_override("font_size",18)
	add_child(caption)
	receipt_line = Label.new()
	receipt_line.name = "DeliveryReceipt"
	receipt_line.position = Vector2(30,367)
	receipt_line.add_theme_font_size_override("font_size",16)
	receipt_line.add_theme_color_override("font_color",Color("#fff3b0"))
	add_child(receipt_line)
	next_button = make_button("Bước tiếp theo",Vector2(30,398),_next)
	load_button = make_button("Nạp ảnh hiện tại",Vector2(192,398),_restore)
	switch_button = make_button("Đổi phiếu thử",Vector2(365,398),_switch)
	motion_button = CheckButton.new()
	motion_button.text = "Giảm chuyển động"
	motion_button.position = Vector2(30,434)
	motion_button.toggled.connect(_motion)
	add_child(motion_button)
	_apply(cases[0].states[0])

func make_button(title:String,p:Vector2,call:Callable) -> Button:
	var b := Button.new()
	b.text = title
	b.position = p
	b.pressed.connect(call)
	add_child(b)
	return b

func _motion(value:bool) -> void:
	reduce = value
	queue_redraw()

func _next() -> void:
	if index+1>=cases[route].states.size():return
	index += 1
	_apply(cases[route].states[index])

func _restore() -> void:
	_apply(current.duplicate(true),true)

func _switch() -> void:
	route = (route+1)%cases.size()
	index = 0
	seen.clear()
	_apply(cases[route].states[0])

func _apply(receipt:Dictionary,restored:bool=false) -> void:
	# A duplicate of the same accepted board state is not a new message.
	# Explicit restores (even of that same board) must never present it as new.
	var same_displayed_state := not restored and current == receipt
	current = receipt
	active_slot = -1
	stamped_id = -1
	age = 0.0
	var slot := int(receipt.slot)
	var key := "%s:%s" % [slot,receipt.from]
	var matching: bool = slot>=0 and slot<receipt.board.size() and receipt.board[slot]!=null and receipt.board[slot].id==receipt.to
	if not restored and receipt.action=="DELIVER_ORDER" and receipt.ok==true and receipt.gold>0 and receipt.from!=receipt.to and matching and not seen.has(key):
		seen[key] = true
		active_slot = slot
		stamped_id = int(receipt.from)
		starts += 1
		receipt_line.text = "Đã giao phiếu #%d · Ô %d nhận phiếu mới #%d" % [stamped_id,slot+1,int(receipt.to)]
	elif not same_displayed_state:
		receipt_line.text = ""
	caption.text = "%s · Kho còn %d" % [("Mở lại bản lưu" if restored else TEXT[index]),receipt.stock]
	next_button.disabled = index+1>=cases[route].states.size()
	queue_redraw()

func frame() -> int:
	if active_slot<0:return -1
	return 3 if reduce else mini(int(age/FRAME_STEP),FRAME_COUNT-1)

func advance(delta:float) -> void:
	if active_slot<0:return
	age += maxf(0.0,delta)
	if age>=FRAME_STEP*FRAME_COUNT:
		active_slot = -1
		stamped_id = -1
	queue_redraw()

func _process(delta:float) -> void:
	advance(delta)

func _draw() -> void:
	if current.is_empty():return
	var font := ThemeDB.fallback_font
	for i in current.board.size():
		var x:float = 30.0+237.0*float(i)
		var row:Variant = current.board[i]
		draw_rect(Rect2(x,85,221,238),Color("#4a2c17"))
		if row == null:
			draw_string(font,Vector2(x+14,115),"Ô %d · Chưa có phiếu" % (i+1),HORIZONTAL_ALIGNMENT_LEFT,-1,19,Color("#fff8eb"))
			continue
		draw_string(font,Vector2(x+14,115),"Ô %d · Phiếu #%d" % [i+1,row.id],HORIZONTAL_ALIGNMENT_LEFT,-1,19,Color("#fff8eb"))
		draw_texture_rect(RICE if row.item=="CROP_01" else GREENS,Rect2(x+74,134,72,72),false)
		draw_string(font,Vector2(x+15,232),"%d %s" % [row.qty,("Lúa" if row.item=="CROP_01" else "Rau Muống")],HORIZONTAL_ALIGNMENT_LEFT,-1,18,Color("#f3e3c3"))
		if i==active_slot:
			draw_texture_rect_region(ATLAS,Rect2(x+9,261,42,42),Rect2(frame()*24,0,24,24))
			draw_string(font,Vector2(x+57,290),"Đã giao #%d" % stamped_id,HORIZONTAL_ALIGNMENT_LEFT,-1,17,Color("#fff3b0"))
