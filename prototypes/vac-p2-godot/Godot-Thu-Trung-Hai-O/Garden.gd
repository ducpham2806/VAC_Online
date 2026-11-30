extends "res://LowPoly.gd"

const GardenArt := preload("res://GardenArt.gd")

func _configure_view() -> void:
	art = GardenArt.new()
	board_path = "/garden"
	action_prefix = "/garden"
	place_name = "vườn"
	yield_name = "lúa"
	board_title = "Vườn lúa"
	clock_text = "Tới mốc lúa chín"
	waiting_state = "Lúa đang lớn"
	empty_state = "Đất trống"
	marker_offset = Vector3(-0.55, 0.25, 1.44)
	cue_offset = Vector3(0.0, 0.96, 0.38)

func _schedule(row: Dictionary, now: int) -> String:
	if not row.stocked:
		return ""
	if row.mature:
		return "Lúa đã chín"
	return "Chín sau %d phút" % _minutes_to_ready(row, now)
