extends Node2D
## Detached readout: on a verified ready Gà Ri tile only.
## Two eggs are a state glyph, not a number of items available for collection.
func apply_sample(raw: Variant) -> void:
	var chosen := ""
	if raw is Dictionary and raw.get("coopOpen") is bool and raw.coopOpen and raw.get("zone") == "COOP" and raw.get("itemId") == "ANI_01" and raw.get("ripe") is bool and raw.ripe:
		var count: Variant = raw.get("cycles")
		if (count is int or count is float) and is_finite(float(count)) and count == floor(count) and count >= 1 and count <= 9007199254740991:
			chosen = "last" if count == 1 else "many"
	$Many.visible = chosen == "many"
	$Last.visible = chosen == "last"
	visible = not chosen.is_empty()
