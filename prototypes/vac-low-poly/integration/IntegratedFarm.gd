extends Node

const FARM := preload("../farm.tscn")
const INVENTORY := preload("./Inventory.tscn")
const WORK := preload("./WorkBoard.tscn")

@export var coop_scene: PackedScene
@export var pond_scene: PackedScene
@export var garden_scene: PackedScene
@export var htx_scene: PackedScene
@export var kitchen_scene: PackedScene
var inventory_view: CanvasLayer
var work_view: CanvasLayer
var farm_view: Node3D
var room_view: Node2D
var room_index := 0

func _ready() -> void:
	get_window().content_scale_size = Vector2i.ZERO
	var farm = FARM.instantiate()
	farm.show_inventory = true
	farm.room_requested.connect(_show_room, CONNECT_DEFERRED)
	farm.inventory_requested.connect(_open_inventory, CONNECT_DEFERRED)
	farm.job_requested.connect(_open_work, CONNECT_DEFERRED)
	farm.work_requested.connect(_open_work, CONNECT_DEFERRED)
	farm_view = farm
	add_child(farm)
	get_viewport().size_changed.connect(_layout_tools)
	_refresh_land()

# Read the same snapshots as the action boards, including on reload.
var revision := 0
func _refresh_land() -> void:
	revision += 1
	var web := get_node_or_null("/root/P2Web")
	var port := OS.get_environment("VAC_P2_EGGS_PORT")
	var reader: Node = web.create_request() if web != null else HTTPRequest.new()
	add_child(reader)
	reader.timeout = 4.0
	reader.request_completed.connect(_snapshot.bind(reader, revision))
	if reader.request("http://127.0.0.1:%s/land" % ["8800" if port.is_empty() else port]) != OK:
		reader.queue_free()
		farm_view.resources.text = "Mất kết nối"

func _snapshot(result: int, code: int, _headers: PackedStringArray, body: PackedByteArray, reader: Node, version: int) -> void:
	reader.queue_free()
	if version != revision:
		return
	if result == HTTPRequest.RESULT_SUCCESS and code == 200:
		var data: Variant = JSON.parse_string(body.get_string_from_utf8())
		if data is Dictionary and data.has("plots"):
			farm_view.sync_land(data)
			return
	farm_view.resources.text = "Kiểm tra bản lưu" if code == 409 else "Chưa đọc được đất"

var tools: Panel
var note: Label
var lines: Array[Label] = []

func _show_farm() -> bool:
	if room_view != null:
		if room_view.busy:
			farm_view._select_region(room_index)
			return false
		if room_index == 4:
			farm_view.show_kitchen()
			_refresh_land()
		remove_child(room_view)
		room_view.queue_free()
		room_view = null
		tools = null
		lines.clear()
		farm_view.set_sidebar(0)
	return true

func _show_room(index: int) -> void:
	if inventory_view != null or work_view != null or not _show_farm():
		return
	room_index = index
	var scene: PackedScene = [garden_scene, pond_scene, coop_scene, htx_scene, kitchen_scene][index]
	var view = scene.instantiate()
	view.show_farm_return = true
	view.farm_requested.connect(_show_farm, CONNECT_DEFERRED)
	room_view = view
	# Keep the original dispatcher, timers and confirmations. Only its controls
	# belong on the map. The standalone board remains usable in isolation.
	view.hide()
	add_child(view)
	if index == 4:
		farm_view.show_kitchen(view.art)
		view.motion_button.button_pressed = farm_view.life.reduced
		view.motion_button.toggled.connect(func(value: bool) -> void: farm_view.life.reduced = value)
	elif index != 3:
		view.art.hide()
	farm_view.camera.make_current()
	var layer := CanvasLayer.new()
	layer.name = "Tools"
	layer.layer = 2
	view.add_child(layer)
	tools = Panel.new()
	layer.add_child(tools)
	var style: StyleBoxFlat = farm_view._rounded(Color("#fff4d9"))
	style.shadow_size = 5
	style.shadow_color = Color("#43291945")
	tools.add_theme_stylebox_override("panel", style)
	var heading := _line()
	heading.text = farm_view.TITLES[index]
	heading.add_theme_font_size_override("font_size", 19)
	_place(heading, 14, 8, 130)
	note = _line()
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	view.farm_return_button.text = "Đóng"
	_mount(view.farm_return_button)
	if index == 4:
		for button in [view.cook_button, view.collect_button, view.clock_button, view.reload_button, view.motion_button]:
			_mount(button)
	else:
		_mount(view.board_button)
		for button in (view.delivery_buttons if index == 3 else view.harvest_buttons):
			_mount(button)
			lines.append(_line())
		if index != 3:
			_mount(view.clock_button)
		if index == 0:
			_mount(view.switch_beds)
	view.request.request_completed.connect(_after_action)
	_layout_tools()

func _after_action(_result: int, _code: int, _headers: PackedStringArray, _body: PackedByteArray) -> void:
	if room_index in [0, 1, 2] and room_view != null:
		var state: Dictionary = room_view.current
		if state.get("results", []) == [true] and state.has("targetIds"):
			farm_view.life.visit(state.targetIds[0])
	_layout_tools()
	_refresh_land()

func _mount(button: BaseButton) -> void:
	button.reparent(tools, false)
	button.pressed.connect(_update_notes, CONNECT_DEFERRED)
	button.custom_minimum_size = Vector2(0, 44)
	button.add_theme_font_size_override("font_size", 14)
	if button is Button:
		button.clip_text = true

func _line() -> Label:
	var label := Label.new()
	tools.add_child(label)
	label.add_theme_font_size_override("font_size", 13)
	label.add_theme_color_override("font_color", Color("#4e331d"))
	label.clip_text = true
	return label

func _place(item: Control, x: float, y: float, w: float, h: float = 44) -> void:
	item.position = Vector2(x, y)
	item.size = Vector2(w, h)

func _layout_tools() -> void:
	if tools == null:
		return
	var size := get_viewport().get_visible_rect().size
	var w := clampf(size.x * 0.33, 266, 306)
	farm_view.set_sidebar(w + 20)
	_place(tools, size.x - w - 10, 8, w, minf(368, size.y - 78))
	var v = room_view
	_place(v.farm_return_button, w - 90, 8, 82)
	_place(note, 10, 56, w - 20, 46)
	if room_index == 4:
		_place(note, 12, 58, w - 24, 94)
		for b in [v.cook_button, v.collect_button, v.reload_button]:
			_place(b, 10, 158, w - 20)
		_place(v.clock_button, 10, 207, w - 20)
		_place(v.motion_button, 10, 257, w - 20)
		v.motion_button.add_theme_color_override("font_color", Color("#473020"))
	else:
		_place(v.board_button, 8, 8, w - 104)
		var orders := room_index == 3
		var buttons: Array = v.delivery_buttons if orders else v.harvest_buttons
		for slot in buttons.size():
			var y := 103 + slot * (68 if orders else 51)
			if orders:
				lines[slot].autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
				_place(lines[slot], 10, y, w - 124, 66)
				_place(buttons[slot], w - 109, y + 6, 101)
			else:
				_place(lines[slot], 10, y, w - 145)
				_place(buttons[slot], w - 137, y, 129)
		if not orders:
			_place(v.clock_button, 10, 258, w - 20)
		if room_index == 0:
			_place(v.switch_beds, 10, 206, w - 20)
	_update_notes()

func _update_notes() -> void:
	if tools == null:
		return
	var v = room_view
	if room_index == 4:
		note.text = "\n".join([v.dish_title.text + " · " + v.stage.text, v.stock.text, v.feedback.text])
		return
	v.board_button.visible = not v.board_open
	tools.get_child(0).visible = v.board_open
	if room_index == 3:
		note.text = v.inventory_label.text.replace("   ", " ").replace("  ", " ") + "\n" + v.caption.text
		for slot in lines.size():
			var order: Variant = v.current.board[slot] if v.board_open and not v.current.is_empty() else null
			lines[slot].text = "Chưa có phiếu"
			if order != null:
				var details := PackedStringArray()
				for item in order.lines:
					details.append("%s %d/%d" % [item.name, item.have, item.qty])
				details.append("+%d vàng · %d XP" % [order.reward, order.xp])
				lines[slot].text = "\n".join(details)
	else:
		note.text = v.status.text
		if room_index == 1 and v.board_open:
			note.text += " · " + v.mud_label.text
		for slot in lines.size():
			lines[slot].visible = v.states[slot].visible
			lines[slot].text = v.states[slot].text.get_slice("·", 1).strip_edges() + "\n" + v.schedules[slot].text.replace("Còn ", "").replace("Lứa kế sau ", "").replace(" nữa", "").replace(" phút", "p")

func _open_inventory() -> void:
	if inventory_view != null or work_view != null or farm_view == null or not _show_farm():
		return
	farm_view.process_mode = Node.PROCESS_MODE_DISABLED
	var inventory = INVENTORY.instantiate()
	inventory.dismissed.connect(_close_inventory, CONNECT_DEFERRED)
	inventory_view = inventory
	add_child(inventory)

func _close_inventory() -> void:
	if inventory_view == null:
		return
	remove_child(inventory_view)
	inventory_view.queue_free()
	inventory_view = null
	farm_view.process_mode = Node.PROCESS_MODE_INHERIT
	farm_view.inventory_button.grab_focus()
	_refresh_land()


func _open_work(requested_job := "") -> void:
	if farm_view == null or inventory_view != null or work_view != null or not _show_farm():
		return
	farm_view.process_mode = Node.PROCESS_MODE_DISABLED
	var work = WORK.instantiate()
	work.requested_job = requested_job
	work.life = farm_view.life
	work.step_completed.connect(_refresh_land)
	work.dismissed.connect(_close_work, CONNECT_DEFERRED)
	work_view = work
	add_child(work)

func _close_work() -> void:
	if work_view == null:
		return
	if not work_view.completed_tile.is_empty() and not work_view.walked:
		farm_view.life.visit(work_view.completed_tile)
	remove_child(work_view)
	work_view.queue_free()
	work_view = null
	farm_view.process_mode = Node.PROCESS_MODE_INHERIT
	farm_view.work_button.grab_focus()
	_refresh_land()
