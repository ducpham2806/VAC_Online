extends CenterContainer
## Read-only projection of both preview contexts, never a real order or a reward.

var rows: Array = []
var lane := 0
var step := 0

func _ready() -> void:
	var raw: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://fixtures/fresh.json"))
	if raw is Array:
		rows = raw
	$Content/Controls/Next.pressed.connect(_advance)
	$Content/Controls/Load.pressed.connect(_show)
	$Content/Controls/Other.pressed.connect(_switch)
	$Content/Controls/Next.grab_focus()
	_show()

func _advance() -> void:
	if rows.is_empty():
		return
	step = (step+1) % rows[lane].steps.size()
	_show()

func _switch() -> void:
	if rows.is_empty():
		return
	lane = (lane+1) % rows.size()
	step = 0
	_show()

func _show() -> void:
	if rows.is_empty():
		$Content/Status.text = "Chưa có dữ liệu phát lại."
		return
	var row: Dictionary = rows[lane]
	var snap: Dictionary = row.steps[step]
	$Content/Note.text = "P2 thử nghiệm · Hạ sau Xuân · %s · Lv.%d" % [str(snap.label),int(snap.level)]
	$Content/Capacity.text = "%s · %s" % [str(row.name),"Đủ XP lên cấp" if int(row.short) == 0 else "Thiếu 1 XP để lên cấp"]
	$Content/Meter.text = "Gieo mới: không đúng mùa" if not snap.sowable else "Gieo mới: đúng mùa"
	$Content/Status.text = "P2: có thể được chọn cho đơn mới" if snap.eligible else "P2: chưa mở ở cấp này"
	$Content/Buckets.text = "Kho: %d/%d · Chưa đủ hàng để giao" % [int(snap.stock),int(snap.needed)] if snap.needed != null and snap.shortage else "Kho: %d · Không có số lượng đơn mẫu" % int(snap.stock)
	$Content/Receipt.text = "P1 giữ nguyên: không chọn cây này" if not snap.p1 else "P1: có thể chọn cây này"
