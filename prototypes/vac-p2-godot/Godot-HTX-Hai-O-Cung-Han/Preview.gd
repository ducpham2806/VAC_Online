extends CenterContainer
const SEASONS := {"THU":"Thu", "DONG":"Đông"}
const NAMES := {"CROP_09":"Mía", "CROP_N01":"Cải Cúc / Su Hào", "CROP_01":"Lúa"}
var fixture: Dictionary = {}
var step := 0
var detail := false

func _ready() -> void:
	var raw: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://fixtures/gates.json"))
	if raw is Dictionary and raw.get("stages", []) is Array and not raw.get("stages", []).is_empty():
		fixture = raw
	$Content/Controls/Next.pressed.connect(_advance)
	$Content/Controls/Load.pressed.connect(_show)
	$Content/Controls/Other.pressed.connect(_toggle)
	$Content/Controls/Next.grab_focus()
	_show()

func _advance() -> void:
	if fixture.is_empty():
		return
	step = (step + 1) % fixture.stages.size()
	_show()

func _toggle() -> void:
	detail = not detail
	_show()

func _show() -> void:
	if fixture.is_empty():
		$Content/Status.text = "Chưa có dữ liệu phát lại."
		return
	var s: Dictionary = fixture.stages[step]
	$Content/Note.text = "Mùa %s · Bắc Bộ · Đợt 1 · Cảnh thử" % SEASONS.get(s.season, "?")
	$Content/Capacity.text = "Đối chứng giữ nguyên" if detail else "Hai ô HTX cùng hết hạn"
	$Content/Meter.text = ["Còn 1 ms","Vừa đến hạn","Mở lại và thử lần nữa"][step]
	if detail:
		$Content/Status.text = "Kho và vàng không đổi" if s.balanceUnchanged else "Kho hoặc vàng đã đổi"
		$Content/Buckets.text = "Lượt rút mẫu: %d" % int(s.draws)
	else:
		var left := _describe(s, 0)
		var right := _describe(s, 2)
		$Content/Status.text = "Ô 1: %s · Ô 3: %s" % [left, right]
		$Content/Buckets.text = "Ô mới: %d · Lượt rút mẫu: %d" % [s.issued.size(), int(s.draws)]
	$Content/Receipt.text = "Ô 2: Mía #%d · Không đổi" % int(fixture.heldId) if s.heldUnchanged else "Ô 2 đã thay đổi"
	$Content/Controls/Other.text = "Về bảng HTX" if detail else "Xem đối chứng"

func _describe(s: Dictionary, i: int) -> String:
	if s.ids[i] == null:
		return "Chờ %d ms" % int(s.wait[i])
	return "%s #%d" % [NAMES.get(s.rows[i], s.rows[i]), int(s.ids[i])]
