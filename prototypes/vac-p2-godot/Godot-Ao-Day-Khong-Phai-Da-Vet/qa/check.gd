extends SceneTree

var good := 0
var total := 0

func _initialize() -> void:
	call_deferred("_check")

func _ok(value: bool, label: String) -> void:
	total += 1
	if value: good += 1
	else: print("FAIL ", label)

func _check() -> void:
	root.size = Vector2i(844,390) if OS.get_environment("VAC_DREDGE_VIEW") == "compact" else Vector2i(1280,720)
	var p = load("res://Preview.tscn").instantiate()
	root.add_child(p)
	p.set_process(false)
	await process_frame
	var box: Control = p.get_node("Content")
	var controls = p.get_node("Content/Controls")
	var status: Label = p.get_node("Content/Status")
	var receipt: Label = p.get_node("Content/Receipt")
	var meter: ProgressBar = p.get_node("Content/Meter")
	var cap: Label = p.get_node("Content/Capacity")
	var buckets: Label = p.get_node("Content/Buckets")
	_ok(Rect2(Vector2.ZERO, root.get_visible_rect().size).encloses(box.get_global_rect()),"box within viewport")
	_ok(controls.get_node("Next").has_focus(), "first button initially focused")
	var initial := cap.text
	for lane in range(2):
		controls.get_node("Reduced").toggled.emit(lane == 1)
		_ok(meter.value == meter.max_value - 1 and receipt.text.is_empty(), "nearly filled without receipt")
		controls.get_node("Next").pressed.emit()
		_ok(meter.value == meter.max_value and status.text.contains("chưa vét"), "full distinct from dredged")
		_ok(receipt.text.is_empty(), "full never grants reward cue")
		controls.get_node("Next").pressed.emit()
		_ok(meter.value == meter.max_value and status.text == "Chưa vét: thiếu thể lực.", "rejected leaves cap intact")
		_ok(receipt.text.is_empty() and buckets.text.begins_with("Kho: 0"), "rejected never grants reward")
		controls.get_node("Next").pressed.emit()
		var amount: int = int(p.rows[lane].actions[3].buckets)
		_ok(meter.value == 0 and status.text.begins_with("Đã vét"), "accepted drains")
		_ok(receipt.text == "+%d xô bùn vào kho" % amount and amount > 0, "committed inventory cue")
		_ok((p.cue_time > 0.0) == (lane == 0), "reduced motion static")
		p._process(0.8)
		_ok(receipt.text.is_empty() == (lane == 0), "normal cue expires, reduced stays")
		controls.get_node("Load").pressed.emit()
		_ok(receipt.text.is_empty() and p.cue_time == 0.0 and meter.value == 0, "loading accepted snapshot no replay")
		controls.get_node("Next").pressed.emit()
		_ok(receipt.text.is_empty() and status.text.begins_with("Không vét thêm"), "duplicate never cues or awards")
		controls.get_node("Next").pressed.emit()
		_ok(status.text.begins_with("Đã nạp lại") and buckets.text.begins_with("Kho: %d" % amount), "saved buckets kept")
		_ok(controls.get_node("Next").disabled, "no repeated advance beyond last")
		if lane == 0:
			controls.get_node("Other").pressed.emit()
			_ok(initial != cap.text, "second independent pond receives own label")
	print("RESULT %d/%d" % [good,total])
	quit(0 if good == total else 1)
