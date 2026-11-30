extends CenterContainer
const PATH := "res://frames/CROP_N01_%d.png"
const LABELS := ["Mầm", "Cây non", "Cây lớn, chưa thu", "Chín, có thể thu"]
var stage := 0
var ready_to_harvest := false
func _ready() -> void:
	$Content.move_child($Content/Crop,2)
	$Content/Controls/Next.pressed.connect(_advance)
	$Content/Controls/Load.pressed.connect(_show)
	$Content/Controls/Other.pressed.connect(_reset)
	$Content/Controls/Next.grab_focus()
	_show()

func _advance() -> void:
	stage = (stage+1) % LABELS.size()
	_show()

func _reset() -> void:
	stage = 0
	_show()

func _show() -> void:
	ready_to_harvest = stage==LABELS.size()-1
	$Content/Note.text = "CROP_N01 · Bắc Bộ · Đợt 1 · Bản nháp"
	$Content/Capacity.text = "Cải Cúc và Su Hào"
	$Content/Meter.text = "Giai đoạn %d / %d" % [stage+1,LABELS.size()]
	$Content/Status.text = LABELS[stage]
	$Content/Buckets.text = "Thu / Đông · Cấp 6"
	$Content/Receipt.text = "Cảnh kiểm tra riêng, không thu hoạch"
	$Content/Controls/Next.text = "Giai đoạn tới"
	$Content/Controls/Load.text = "Vẽ lại"
	$Content/Controls/Other.text = "Về mầm"
	$Content/Crop.texture = load(PATH % stage)
