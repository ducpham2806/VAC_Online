extends CenterContainer

const SEASONS := {"THU":"Thu", "DONG":"Đông"}
const NAMES := {"CROP_09":"Mía", "CROP_N01":"Cải Cúc / Su Hào", "CROP_01":"Lúa"}
var fixture: Dictionary = {}
var step := 0
var detail := false

func _ready() -> void:
	var raw: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://fixtures/gates.json"))
	if raw is Dictionary and raw.get("snapshots", []) is Array and not raw.get("snapshots", []).is_empty():
		fixture = raw
	$Content/Controls/Next.pressed.connect(_advance)
	$Content/Controls/Load.pressed.connect(_show)
	$Content/Controls/Other.pressed.connect(_toggle)
	$Content/Controls/Next.grab_focus()
	_show()

func _advance() -> void:
	if fixture.is_empty():
		return
	step = (step + 1) % fixture.snapshots.size()
	_show()

func _toggle() -> void:
	detail = not detail
	_show()

func _show() -> void:
	if fixture.is_empty():
		$Content/Status.text = "Chưa có dữ liệu phát lại."
		return
	var s: Dictionary = fixture.snapshots[step]
	var names := PackedStringArray()
	for id in s.lines:
		names.append(NAMES.get(id, id))
	$Content/Note.text = "Mùa %s · Bắc Bộ · Đợt 1 · Cảnh thử" % SEASONS.get(s.season, "?")
	$Content/Capacity.text = "Đối chứng bộ xử lý P1" if detail else "Đơn mới P2 · Ô vừa bỏ"
	if detail:
		$Content/Meter.text = "Vừa bỏ đơn" if s.p1Success == null else ("P1 đã lấp ô" if s.p1Success else "P1 chưa lấp ô")
		$Content/Status.text = "Không sinh thưởng" if s.balanceUnchanged else "Số vàng đã thay đổi"
		$Content/Buckets.text = "Mẫu dùng bộ xử lý cục bộ"
	else:
		$Content/Meter.text = ("Chờ %s" % ("10 phút" if int(s.remaining) == 600000 else "%d ms" % int(s.remaining))) if int(s.remaining) > 0 else "Đã tới hạn"
		$Content/Status.text = "Chưa lấy mẫu" if names.is_empty() else " / ".join(names)
		$Content/Buckets.text = "Lượt rút mẫu: %d · %s" % [int(s.draws), "Chưa xét vụ của mía" if s.sugarEligible == null else ("Có thể chọn mía" if s.sugarEligible else "Mía hết cửa mùa")]
	$Content/Receipt.text = "Đơn giữ riêng: %s · Không tự giao" % NAMES.get(s.held, s.held)
	$Content/Controls/Other.text = "Về cảnh thử P2" if detail else "So với P1"
