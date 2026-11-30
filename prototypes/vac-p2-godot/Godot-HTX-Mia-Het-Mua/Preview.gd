extends CenterContainer

const SEASONS := {"THU":"Cuối Thu", "DONG":"Đầu Đông", "XUAN":"Đầu Xuân năm sau"}
var fixture: Dictionary = {}
var step := 0
var receipt_mode := false

func _ready() -> void:
	var raw: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://fixtures/window.json"))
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
	receipt_mode = false
	_show()

func _toggle() -> void:
	receipt_mode = not receipt_mode
	_show()

func _show() -> void:
	if fixture.is_empty():
		$Content/Status.text = "Chưa có dữ liệu phát lại."
		return
	$Content/Capacity.text = fixture.name
	$Content/Controls/Other.text = "So mùa vụ" if receipt_mode else "Đơn đã mở"
	if receipt_mode:
		var receipt: Dictionary = fixture.receipt
		$Content/Note.text = "Đầu Đông · Phát lại biên nhận giả lập"
		$Content/Meter.text = "Đơn mẫu đã mở cuối Thu vẫn giao được khi đủ hàng."
		$Content/Status.text = "Đã giao %d mía · Nhận %d vàng" % [int(receipt.qty), int(receipt.added)]
		$Content/Buckets.text = "Số dư ảnh thử: %d → %d" % [int(receipt.before), int(receipt.after)]
		$Content/Receipt.text = "Không mời giao lại và không cấp đơn thật."
		return
	var snap: Dictionary = fixture.snapshots[step]
	$Content/Note.text = "%s · %s" % [SEASONS[snap.season], "Ảnh danh sách ứng viên P2"]
	$Content/Meter.text = "Gieo mới theo mùa: %s" % ("đúng mùa" if snap.sowSeason else "không đúng mùa")
	$Content/Status.text = "Làm mới ô trống: %s" % ("có thể chọn mía" if snap.fresh else "không chọn mía")
	$Content/Buckets.text = "Đơn thay sau giao: %s" % ("có thể chọn mía" if snap.replacement else "không chọn mía")
	$Content/Receipt.text = "P1: không có mía trong danh sách đơn" if not snap.p1 else "P1: có mía trong danh sách đơn"
