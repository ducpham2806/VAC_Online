extends Node2D

func _ready() -> void:
	var raw: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://TrangThai.json"))
	var data: Dictionary = raw if raw is Dictionary else {}
	$Missing.apply_sample(data.get("partial"))
	$Ready.apply_sample(data.get("complete"))
	$Retired.apply_sample(data.get("retired"))
