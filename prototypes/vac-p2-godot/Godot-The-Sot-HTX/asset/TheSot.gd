extends Node2D
## Display only. Counts come from the selected active order snapshot, not a delivery handler.
## A missing, invalid or retired order yields no badge.
func apply_sample(raw: Variant) -> void:
	var chosen := ""
	if raw is Dictionary:
		var tracked: Variant = raw.get("trackedId")
		var active: Variant = raw.get("activeId")
		var lines: Variant = raw.get("lines")
		if _count(tracked, 1) and _count(active, 1) and active == tracked and lines is Array and lines.size() in range(1,4):
			var seen: Dictionary = {}
			chosen = "full"
			for line in lines:
				if not line is Dictionary or not line.get("itemId") is String or line.itemId.strip_edges().is_empty() or seen.has(line.itemId) or not _count(line.get("required"), 1) or not _count(line.get("onHand"), 0):
					chosen = ""
					break
				seen[line.itemId] = true
				if line.onHand < line.required:
					chosen = "missing"
	$Missing.visible = chosen == "missing"
	$Full.visible = chosen == "full"
	visible = not chosen.is_empty()

func _count(value: Variant, minimum: int) -> bool:
	if not (value is int or value is float):
		return false
	return is_finite(float(value)) and value == floor(value) and value >= minimum and value <= 9007199254740991
