extends Node2D
## Detached preview scene only; no input, no timer, no effect on plot state.

func _ready() -> void:
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://TrangThai.json"))
	var data: Dictionary = parsed if parsed is Dictionary else {}
	apply_sample($DangLon, data.get("growing_before"))
	apply_sample($DenGio, data.get("ready_at"))
	apply_sample($DaGat, data.get("empty_after"))

func apply_sample(prop: Node2D, raw: Variant) -> void:
	var marker := "empty"
	if raw is Dictionary and raw.get("itemId") is String and not raw.itemId.is_empty():
		if raw.get("marker") in ["growing", "ready"]:
			marker = raw.marker
	prop.set("marker", marker)
