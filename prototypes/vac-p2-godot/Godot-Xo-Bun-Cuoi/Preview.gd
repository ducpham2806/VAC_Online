extends CenterContainer
var fixture: Dictionary = {}
var order := 0
var stage := 0

func _ready() -> void:
	var raw: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://fixtures/gates.json"))
	if raw is Dictionary and raw.get("rows", []) is Array and raw.rows.size() == 2:
		fixture = raw
	$Content/Controls/Next.pressed.connect(_advance)
	$Content/Controls/Load.pressed.connect(_show)
	$Content/Controls/Other.pressed.connect(_swap)
	$Content/Controls/Next.grab_focus()
	_show()

func _advance() -> void:
	stage = (stage + 1) % 3
	_show()

func _swap() -> void:
	order = 1 - order
	stage = 0
	_show()

func _show() -> void:
	if fixture.is_empty():
		$Content/Status.text = "Chưa có dữ liệu phát lại."
		return
	var r: Dictionary = fixture.rows[order]
	var winner: int = r.ids.find(r.winner) + 1
	var loser: int = r.ids.find(r.loser) + 1
	$Content/Note.text = "Chương 2 · Cảnh thử P2 · Xô cuối"
	$Content/Capacity.text = "Thử ô %d trước, rồi ô %d" % [winner, loser]
	$Content/Controls/Other.text = "Đổi thứ tự"
	if stage == 0:
		$Content/Meter.text = "Kho: %d xô" % int(r.ready.mud)
		$Content/Status.text = "Cả hai ô lúa đã tưới"
		$Content/Buckets.text = "Chưa bón xô cuối"
		$Content/Receipt.text = "Chưa có biên nhận mới"
		return
	$Content/Meter.text = "Kho: %d xô" % int(r.spent.mud)
	$Content/Status.text = "Ô %d Hoàng Kim · Ô %d hết bùn" % [winner, loser] if r.accepted == [true,false] and r.winnerStatePreserved and r.loserStatePreserved else "Kết quả hai ô không nhất quán"
	var fx := int(r.successFx.size()) if stage == 1 else int(r.reopenFx.size())
	$Content/Buckets.text = "Báo Hoàng Kim: %d · Đếm bón: +%d" % [fx,int(r.spent.counter-r.ready.counter)]
	if stage == 1:
		$Content/Receipt.text = "Lượt rút: %d / %d" % [int(r.draws[0]),int(r.draws[1])]
	else:
		$Content/Receipt.text = "Thu %d lúa · Chưa bán" % int(r.harvestQty) if r.noHarvestGold else "Thu hoạch có vàng bất thường"
