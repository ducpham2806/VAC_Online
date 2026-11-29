extends Node2D
var source: Dictionary = {}

func _ready() -> void:
	var raw: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://TrangThai.json"))
	if raw is Dictionary:
		source = raw
	$Replay.pressed.connect(replay)
	replay.call_deferred()

func replay() -> void:
	$Golden.play_for(source.get("golden"), source.get("target"))
	$Ordinary.play_for(source.get("ordinary"), source.get("target"))
