extends CenterContainer
## Only immutable P2 offline receipts; this screen cannot issue a game action.

const DATA := "res://fixtures/pond.json"
var rows: Array = []
var lane := 0
var step := 0
var cue_time := 0.0
var reduced := false

func _ready() -> void:
	var raw: Variant = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	if raw is Array:
		rows = raw
	$Content/Controls/Next.pressed.connect(_next)
	$Content/Controls/Load.pressed.connect(_sync.bind(false))
	$Content/Controls/Other.pressed.connect(_other)
	$Content/Controls/Reduced.toggled.connect(_motion)
	$Content/Controls/Next.grab_focus()
	_sync(false)

func _process(delta: float) -> void:
	if cue_time <= 0.0 or reduced:
		return
	cue_time = maxf(0.0, cue_time - delta)
	$Content/Receipt.modulate.a = clampf(cue_time * 4.0, 0.0, 1.0)
	if cue_time == 0.0:
		$Content/Receipt.text = ""

func _next() -> void:
	if rows.is_empty():
		return
	var actions: Array = rows[lane].actions
	if step < actions.size() - 1:
		step += 1
		_sync(true)

func _other() -> void:
	if not rows.is_empty():
		lane = (lane + 1) % rows.size()
	step = 0
	_sync(false)

func _motion(value: bool) -> void:
	reduced = value
	_sync(false)

func _sync(fresh: bool) -> void:
	$Content/Receipt.text = ""
	$Content/Receipt.modulate.a = 1.0
	cue_time = 0.0
	if rows.is_empty():
		$Content/Capacity.text = "Chưa có dữ liệu ao."
		$Content/Controls/Next.disabled = true
		return
	var row: Dictionary = rows[lane]
	var actions: Array = row.actions
	var state: Dictionary = actions[step]
	var cap: int = int(row.capacity)
	var mud: int = int(state.mud)
	$Content/Capacity.text = "Bùn ao: %d/%d · Ô %s" % [mud, cap, row.tileId]
	$Content/Meter.max_value = cap
	$Content/Meter.value = mud
	$Content/Buckets.text = "Kho: %d xô bùn · Thể lực: %d" % [int(state.buckets), int(state.energy)]
	var status := "Đang tích bùn."
	match state.id:
		"filled": status = "Ao đầy bùn · chưa vét."
		"denied": status = "Chưa vét: thiếu thể lực."
		"dredged": status = "Đã vét · bùn đã vào kho." if state.accepted == true else "Chưa có biên nhận vét."
		"duplicate": status = "Không vét thêm: thiếu thể lực."
		"reloaded": status = "Đã nạp lại ảnh kết quả."
	$Content/Status.text = status
	if fresh and state.id == "dredged" and state.accepted == true:
		var prior: Dictionary = actions[step - 1]
		$Content/Receipt.text = "+%d xô bùn vào kho" % (int(state.buckets) - int(prior.buckets))
		if not reduced:
			cue_time = 0.75
	$Content/Controls/Next.disabled = step == actions.size() - 1
