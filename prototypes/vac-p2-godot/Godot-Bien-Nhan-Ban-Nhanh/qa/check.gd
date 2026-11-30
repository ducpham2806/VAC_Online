extends SceneTree
var checks := 0
var failures := 0
func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failures += 1
		print("FAIL ", what)
func _initialize() -> void:
	call_deferred("run")
func run() -> void:
	var view = load("res://Preview.tscn").instantiate()
	root.add_child(view)
	check(view.store.gold == 17 and view.active == "", "initial quiet")
	view.greens_one.pressed.emit()
	check(view.cursor == 0 and view.store.gold == 17 and view.active == "", "unexpected script step rejected")
	view.rice_two.pressed.emit()
	check(view.store.gold == 25 and view.store.rice == 1 and view.store.greens == 1, "rice exact balance and count")
	check(view.active == "CROP_01" and view.earned == 8, "rice precise total and row")
	view._process(0.21)
	check(view.effective_frame == 4, "normal animation moves")
	view.motion.button_pressed = true
	view._process(0.16)
	check(view.effective_frame == 3, "reduced motion pins frame")
	view.reopen_button.pressed.emit()
	check(view.store.gold == 25 and view.active == "" and view.earned == 0, "reopen quiet")
	view.rice_two.pressed.emit()
	check(view.store.gold == 25 and view.active == "" and view.earned == 0 and "Không đủ" in view.note, "short stock silent")
	view.greens_one.pressed.emit()
	check(view.store.gold == 31 and view.store.rice == 1 and view.store.greens == 0, "greens applied to correct row")
	check(view.active == "CROP_02" and view.earned == 6, "greens precise receipt and row")
	view.greens_one.pressed.emit()
	check(view.store.gold == 31 and view.active == "" and view.earned == 0, "duplicate greens not sold")
	view.rice_one.pressed.emit()
	check(view.active == "CROP_01" and view.earned == 4 and view.store.gold == 35 and view.store.rice == 0, "final rice actual gain")
	view._process(0.66)
	check(view.active == "" and view.earned == 0, "cue expires")
	view.reopen_button.pressed.emit()
	check(view.store.gold == 35 and view.active == "", "final reopened quiet")
	print("%d/%d Godot actual button callbacks" % [checks - failures, checks])
	root.remove_child(view)
	view.free()
	quit(1 if failures else 0)
