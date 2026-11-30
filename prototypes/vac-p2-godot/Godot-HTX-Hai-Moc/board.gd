extends Control

const FIXTURE := "res://fixtures/htx.json"
const SNAPSHOT_PATH := "user://vac-p2-detached-htx.json"
const NEXT_TEXT := ["Bỏ đơn 1", "Bỏ đơn 3", "Kiểm sớm đơn 1", "Đến hạn đơn 1", "Làm mới đơn 1", "Kiểm sớm đơn 3", "Đến hạn đơn 3", "Làm mới đơn 3", "Đã hết bản thử"]
const CROPS := {"CROP_03": "Ngô Nếp", "CROP_01": "Lúa"}

var records: Array = []
var current: Dictionary = {}
var row_labels: Array[Label] = []
var cursor := 0
var next_button := Button.new()
var reopen_button := Button.new()
var event_text := Label.new()
var season_text := Label.new()
var reopened := false

func _ready() -> void:
	var box := VBoxContainer.new()
	add_child(box)
	box.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 20)
	box.add_theme_constant_override("separation", 9)
	var title := Label.new()
	title.text = "HỢP TÁC XÃ · HAI MỐC CHỜ"
	title.add_theme_font_size_override("font_size", 25)
	box.add_child(title)
	box.add_child(season_text)
	for slot in range(3):
		var row := PanelContainer.new()
		row.custom_minimum_size.y = 45
		var line := Label.new()
		line.name = "Slot%d" % slot
		line.add_theme_font_size_override("font_size", 18)
		row.add_child(line)
		box.add_child(row)
		row_labels.append(line)
	var buttons := HBoxContainer.new()
	buttons.add_theme_constant_override("separation", 12)
	next_button.name = "Next"
	next_button.custom_minimum_size.y = 48
	next_button.pressed.connect(_advance)
	reopen_button.name = "Reopen"
	reopen_button.custom_minimum_size.y = 48
	reopen_button.text = "Mở lại từ bản lưu"
	reopen_button.pressed.connect(_reopen)
	buttons.add_child(next_button)
	buttons.add_child(reopen_button)
	box.add_child(buttons)
	box.add_child(event_text)
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(FIXTURE))
	if not data is Dictionary or data.get("version") != 1 or not data.get("records") is Array or data.records.size() != NEXT_TEXT.size():
		next_button.disabled = true
		reopen_button.disabled = true
		event_text.text = "Không đọc được dữ liệu kiểm thử."
		return
	records = data.records
	_bind_record()

func _advance() -> void:
	if cursor + 1 >= records.size():
		return
	cursor += 1
	reopened = false
	_bind_record()

func _reopen() -> void:
	if current.is_empty():
		return
	# Same reconciled engine snapshot, also round-tripped by the dispatcher test.
	var restored: Variant = JSON.parse_string(FileAccess.get_file_as_string(SNAPSHOT_PATH))
	if restored is Dictionary and restored.get("step") == records[cursor].step:
		current = restored
		reopened = true
		_render()

func _bind_record() -> void:
	current = records[cursor].duplicate(true)
	var file := FileAccess.open(SNAPSHOT_PATH, FileAccess.WRITE)
	reopen_button.disabled = file == null
	if file != null:
		file.store_string(JSON.stringify(current))
		file.close()
	_render()

func _render() -> void:
	var now_ms := int(current.now)
	var orders: Array = current.slots
	var deadlines: Array = current.readyAt
	for i in range(row_labels.size()):
		var order: Variant = orders[i]
		var deadline := int(deadlines[i])
		var value: String
		if order is Dictionary:
			value = "#%d · %s" % [int(order.id), CROPS.get(str(order.crop), str(order.crop))]
		elif deadline > now_ms:
			value = "Còn %d giây" % ceili((deadline - now_ms) / 1000.0)
		else:
			value = "Đã đến hạn · chờ làm mới"
		row_labels[i].text = "Đơn %d   %s" % [i + 1, value]
	next_button.text = NEXT_TEXT[cursor]
	next_button.disabled = cursor + 1 >= records.size()
	season_text.text = "Mùa %s · Bản thử theo mốc giả lập" % ("Xuân" if current.season == "XUAN" else "Hạ")
	var outcomes: Array = current.ok
	if reopened:
		event_text.text = "Đã mở lại; không tự làm mới hay nhận thưởng."
	elif outcomes.is_empty():
		event_text.text = "Chưa có đơn mới từ thao tác này."
	elif true in outcomes:
		event_text.text = "Đã nhận biên nhận cho thao tác hợp lệ."
	else:
		event_text.text = "Chưa đến hạn; đơn và số dư giữ nguyên."
