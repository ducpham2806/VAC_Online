extends Node2D
## Detached demo: read only the generated offline verification fixture.
## A full pond flag describes capacity, not permission to dredge.

func _ready() -> void:
	var raw: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://SoLieuAo.json"))
	var data: Dictionary = raw if raw is Dictionary else {}
	var cap: Variant = data.get("capacity")
	var before := apply_snapshot($Waiting, data.get("waiting_before_harvest"), cap)
	var after := apply_snapshot($Ready, data.get("ready_after_reopen"), cap)
	$WaitingLabel.text = caption(before, cap)
	$ReadyLabel.text = caption(after, cap)

func apply_snapshot(prop: Node2D, snapshot: Variant, capacity: Variant) -> int:
	if not snapshot is Dictionary or not whole(capacity) or int(capacity) < 1:
		prop.visible = false
		return -1
	var mud: Variant = snapshot.get("pondMudCounter")
	if not whole(mud) or int(mud) < 0 or int(mud) > int(capacity):
		prop.visible = false
		return -1
	prop.set("du_bun", int(mud) == int(capacity))
	prop.visible = true
	return int(mud)

func whole(value: Variant) -> bool:
	return (value is int or value is float) and is_finite(float(value)) and float(value) == floor(float(value))

func caption(count: int, capacity: Variant) -> String:
	return "Chưa có dữ liệu ao" if count < 0 else ("Bùn ao: %d/%d" % [count, int(capacity)])
