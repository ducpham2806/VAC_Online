extends SceneTree

var checked := 0
var failed := 0

func _initialize() -> void:
	call_deferred("_run")

func verify(ok: bool, label: String) -> void:
	checked += 1
	if not ok:
		failed += 1
	print(("PASS " if ok else "FAIL ") + label)

func _run() -> void:
	var scene := (load("res://Preview.tscn") as PackedScene).instantiate()
	root.add_child(scene)
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://SoLieuAo.json"))
	var cap: int = int(data.capacity)
	var wait_prop := scene.get_node("Waiting")
	var ready_prop := scene.get_node("Ready")
	verify(wait_prop.visible and not wait_prop.get("du_bun"), "pre-harvest snapshot has waiting mark")
	verify(ready_prop.visible and ready_prop.get("du_bun"), "reopened snapshot has ready mark")
	verify(scene.get_node("WaitingLabel").text == "Bùn ao: %d/%d" % [cap - 1,cap], "waiting denominator comes from fixture")
	verify(scene.get_node("ReadyLabel").text == "Bùn ao: %d/%d" % [cap,cap], "full count caption")
	for id in ["ready_after_harvest","ready_after_reopen","ready_after_next_harvest"]:
		verify(scene.apply_snapshot(ready_prop, data[id], cap) == cap and ready_prop.get("du_bun"), id)
	for invalid in [null, {}, {"pondMudCounter": cap+1}, {"pondMudCounter": -1}, {"pondMudCounter": 1.5}, {"pondMudCounter": "10"}]:
		verify(scene.apply_snapshot(wait_prop, invalid, cap) == -1 and not wait_prop.visible, "invalid fixture hides mark " + str(invalid))
	verify(scene.apply_snapshot(wait_prop, {"pondMudCounter": cap}, "x") == -1 and not wait_prop.visible, "invalid capacity hides mark")
	verify(scene.find_children("*", "BaseButton", true, false).is_empty(), "no action button")
	verify(scene.find_children("*", "CollisionObject2D", true, false).is_empty(), "no collision object")
	print("Godot readout: %d/%d" % [checked-failed,checked])
	quit(0 if failed == 0 else 1)
