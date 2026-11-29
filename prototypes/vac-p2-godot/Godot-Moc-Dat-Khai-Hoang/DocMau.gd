extends Node2D
## Detached readout for verified fixtures. No inputs or timers.

func _ready() -> void:
	var raw: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://TrangThai.json"))
	var data: Dictionary = raw if raw is Dictionary else {}
	apply_sample($DatHoang, data.get("locked"))
	apply_sample($RuongMo, data.get("open"))

func apply_sample(prop: Node2D, raw: Variant) -> void:
	var marker := "unknown"
	if raw is Dictionary and raw.get("plotPresent") is bool:
		if raw.get("marker") == "locked" and raw.get("mapTile") == "w" and not raw.plotPresent:
			marker = "locked"
		elif raw.get("marker") == "open" and raw.get("mapTile") == "F" and raw.plotPresent:
			marker = "open"
	prop.set("marker", marker)
