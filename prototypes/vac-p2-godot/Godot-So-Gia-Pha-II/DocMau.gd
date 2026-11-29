extends Node2D
## The bundled fixture describes the catalogue's two objectives, not a shipped unlock.
func _ready() -> void:
	var raw: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://TrangThai.json"))
	if raw is not Dictionary or not raw.get("live") is bool or raw.live or not raw.get("ordinary") is Dictionary or not raw.get("golden") is Dictionary:
		return
	$Before.apply_progress(raw.ordinary.get("before"))
	$Dredged.apply_progress(raw.ordinary.get("dredged"))
	$Ordinary.apply_progress(raw.ordinary.get("applied"))
	$Golden.apply_progress(raw.golden.get("applied"))
