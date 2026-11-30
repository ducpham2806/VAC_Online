extends CenterContainer
## A local immutable-receipt player, not an online order or a new game rule.

var rows: Array = []
var lane := 0
var step := 0
var reduced := false
var remaining := 0.0

func _ready() -> void:
	var raw: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://fixtures/held.json"))
	if raw is Array:
		rows = raw
	$Content/Controls/Next.pressed.connect(_advance)
	$Content/Controls/Load.pressed.connect(_show.bind(false))
	$Content/Controls/Other.pressed.connect(_switch)
	$Content/Controls/Reduced.toggled.connect(_motion)
	$Content/Controls/Next.grab_focus()
	_show(false)

func _process(delta: float) -> void:
	if remaining <= 0.0 or reduced:
		return
	remaining = maxf(0.0, remaining-delta)
	$Content/Receipt.modulate.a = clampf(remaining*4.0,0.0,1.0)
	if remaining == 0.0:
		$Content/Receipt.text = ""

func _advance() -> void:
	if rows.is_empty() or step + 1 >= rows[lane].steps.size():
		return
	step += 1
	_show(true)

func _switch() -> void:
	if rows.is_empty():
		return
	lane = (lane+1) % rows.size()
	step = 0
	_show(false)

func _motion(value: bool) -> void:
	reduced = value
	_show(false)

func _show(fresh: bool) -> void:
	$Content/Receipt.text = ""
	$Content/Receipt.modulate.a = 1.0
	remaining = 0.0
	if rows.is_empty():
		$Content/Status.text = "Chưa có dữ liệu phát lại."
		$Content/Controls/Next.disabled = true
		return
	var row: Dictionary = rows[lane]
	var snap: Dictionary = row.steps[step]
	$Content/Note.text = "P2 phát lại · %s" % str(snap.label)
	var held := int(snap.activeId) == int(row.heldId)
	var has_stock := held and int(snap.oldStock) >= int(snap.required)
	var season := "Xuân" if snap.season == "XUAN" else "Hạ"
	$Content/Capacity.text = "%s · %s" % [season, row.name]
	$Content/Meter.text = "Gieo mới: có thể gieo" if snap.sowable else "Gieo mới: không đúng mùa"
	if held:
		$Content/Status.text = "Đơn cũ #%d · %s" % [int(snap.activeId), "Đủ hàng, có thể giao" if has_stock else "Chưa đủ hàng"]
		$Content/Buckets.text = "Kho cây của đơn: %d/%d · Vàng: %d" % [int(snap.oldStock), int(snap.required), int(snap.balance)]
	else:
		$Content/Status.text = "Đơn tiếp theo #%d · %s" % [int(snap.activeId), str(snap.requestedName)]
		$Content/Buckets.text = "Cây còn trong kho: %d · Vàng: %d" % [int(snap.oldStock), int(snap.balance)]
	$Content/Controls/Next.disabled = step+1 >= row.steps.size()
	if fresh and snap.payout != null:
		$Content/Receipt.text = "Đã giao đơn #%d · +%d vàng" % [int(row.heldId), int(snap.payout)]
		if not reduced:
			remaining = 1.25
