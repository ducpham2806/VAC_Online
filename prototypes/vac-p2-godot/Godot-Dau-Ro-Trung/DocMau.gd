extends Node2D

func _ready() -> void:
	var raw: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://TrangThai.json"))
	var data: Dictionary = raw if raw is Dictionary else {}
	$Many.apply_sample(data.get("many"))
	$Last.apply_sample(data.get("last"))
	$Gone.apply_sample(data.get("gone"))
	if $Many.visible:
		$A.text = "Còn %d lứa" % int(data.many.cycles)
	if $Last.visible:
		$B.text = "Lứa cuối · còn %d lứa" % int(data.last.cycles)
