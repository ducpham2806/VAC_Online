extends CenterContainer

const NAMES := {"CROP_N01":"Cải Cúc / Su Hào", "CROP_C01":"Tỏi Lý Sơn / Ớt Xiêm", "CROP_13":"Cà Chua / Cà Tím"}
var fixture: Dictionary = {}
var step := 0
var detail := false

func _ready() -> void:
	var raw: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://fixtures/gates.json"))
	if raw is Dictionary and raw.get("states", []) is Array and not raw.get("states", []).is_empty():
		fixture = raw
	$Content/Controls/Next.pressed.connect(_advance)
	$Content/Controls/Load.pressed.connect(_show)
	$Content/Controls/Other.pressed.connect(_toggle)
	$Content/Controls/Next.grab_focus()
	_show()

func _advance() -> void:
	if fixture.is_empty():
		return
	step = (step + 1) % fixture.states.size()
	_show()

func _toggle() -> void:
	detail = not detail
	_show()

func _row(row: Dictionary) -> String:
	var row_name: String = NAMES[row.id]
	if detail:
		return "%s · Kho %d · %s" % [row_name, int(row.quantity), "Hợp mùa gieo" if row.canSow else "Trái mùa gieo"]
	return "%s · %s · %s" % [row_name, "Có thể chọn" if row.canPick else "Không chọn", row.reason]

func _show() -> void:
	if fixture.is_empty():
		$Content/Status.text = "Chưa có dữ liệu phát lại."
		return
	var state: Dictionary = fixture.states[step]
	$Content/Note.text = "Đầu Xuân · %s · Đợt %d · Cấp %d" % [fixture.region, int(fixture.wave), int(state.level)]
	$Content/Capacity.text = "Đối chiếu kho và mùa gieo" if detail else "Ứng viên thử cho đơn mới"
	$Content/Meter.text = _row(state.rows[0])
	$Content/Status.text = _row(state.rows[1])
	$Content/Buckets.text = _row(state.rows[2])
	$Content/Receipt.text = "P1: không chọn ba loài này." if state.rows.all(func(r): return not r.p1) else "P1: có thay đổi."
	$Content/Controls/Other.text = "Về danh sách ứng viên" if detail else "So kho và mùa gieo"
