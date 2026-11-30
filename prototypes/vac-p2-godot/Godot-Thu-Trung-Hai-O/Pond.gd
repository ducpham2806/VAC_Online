extends "res://LowPoly.gd"

const PondArt := preload("res://PondArt.gd")
var mud_label: Label

func _configure_view() -> void:
	art = PondArt.new()
	board_size = 3
	board_path = "/pond"
	action_prefix = "/pond"
	place_name = "ao"
	yield_name = "cá"
	board_title = "Ao Cá Rô Đồng"
	clock_text = "Tới mốc cá đủ lứa"
	empty_schedule = "Chưa thả cá"
	next_batch_text = "Còn %d lứa · %d phút nữa"
	card_width = 219.0
	marker_offset = Vector3(0, 0.18, 0.78)
	cue_offset = Vector3(0, 0.96, 0)

func _ready() -> void:
	super._ready()
	mud_label = label("", Vector2.ZERO, 15)
	_ink(mud_label, 15)
	mud_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	mud_label.size.x = status.size.x
	_update_controls()

func _layout() -> void:
	super._layout()
	if mud_label != null:
		mud_label.position = status.position + Vector2(0, 27)

func _update_controls() -> void:
	super._update_controls()
	if mud_label != null:
		mud_label.visible = board_open
		if board_open:
			mud_label.text = "Bùn ao: %d/%d" % [int(current.mud), int(current.mudCap)]
