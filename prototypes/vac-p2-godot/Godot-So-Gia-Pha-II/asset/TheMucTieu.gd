extends Node2D
## Render-only: never chooses the quest, checks access or sends a farming command.
@export var label := ""
var completed := false

func apply_progress(data: Variant) -> void:
	completed = false
	$State.text = "—"
	if data is Array and data.size() == 2:
		var opened := _objective(data[0], "DREDGE")
		var fed := _objective(data[1], "APPLY_MUD")
		if not opened.is_empty() and not fed.is_empty():
			completed = data[0].done and data[1].done
			$State.text = "Vét %s    ·    Bón %s" % [opened,fed]
	$Title.text = label
	$Complete.text = "Đủ mục tiêu" if completed else "Chưa đủ"

func _objective(x: Variant, key: String) -> String:
	if x is not Dictionary or not x.get("key") is String or x.key != key or not x.get("done") is bool:
		return ""
	var have: Variant = x.get("have")
	var target: Variant = x.get("target")
	if not _count(have) or not _count(target) or target < 1 or have > target or x.done != (have == target):
		return ""
	return "%d/%d" % [int(have),int(target)]

func _count(value: Variant) -> bool:
	return (value is int or value is float) and is_finite(float(value)) and value == floor(value) and value >= 0 and value <= 9007199254740991
