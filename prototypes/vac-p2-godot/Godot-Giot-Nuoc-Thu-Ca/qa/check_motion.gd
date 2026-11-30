extends SceneTree

var checks := 0
var failed := 0

func _initialize() -> void:
	call_deferred("run")

func check(ok: bool, message: String) -> void:
	checks += 1
	if not ok:
		failed += 1
		printerr("FAIL: ", message)

func run() -> void:
	var compact := OS.get_cmdline_user_args().has("--compact")
	if compact:
		root.size = Vector2i(844, 390)
	else:
		root.size = Vector2i(1280, 720)
	var p = load("res://Preview.tscn").instantiate()
	root.add_child(p)
	p.automatic = false
	var steps: Button
	var reload: Button
	var swap: Button
	var motion: CheckButton
	for child in p.get_children():
		if child is CheckButton and child.text == "Giảm chuyển động":
			motion = child
		elif child is Button:
			match child.text:
				"Bước tiếp theo": steps = child
				"Nạp lại ảnh chụp": reload = child
				"Đổi hai vị trí": swap = child
	check(motion != null, "real reduced-motion toggle is present")
	check(steps != null and reload != null and swap != null, "real fixture buttons are present")
	var set_motion := func(enabled: bool):
		if motion != null:
			motion.button_pressed = enabled
	const STATIC_FRAME := 3
	for route in range(2):
		if route > 0:
			swap.pressed.emit()
		set_motion.call(false)
		check(p.fixture.ids[0] == ("P25_8" if route == 0 else "P27_8"), "real swap selects opposite named tile")
		check(p.frame(0)==-1 and p.frame(1)==-1, "opening/reset does not animate")
		steps.pressed.emit()
		check(p.frame(0)==-1 and p.frame(1)==-1 and p.occupied==[true,true], "rejected first harvest is silent")
		steps.pressed.emit()
		check(p.frame(0)==0 and p.frame(1)==-1, "normal mode starts genuine receipt at its tile+frame 0")
		p.tick(p.STEP*1.5)
		check(p.frame(0)==1 and p.frame(1)==-1, "normal exact frame/time unchanged")
		set_motion.call(true)
		check(p.frame(0)==STATIC_FRAME and p.frame(1)==-1, "in-flight toggle selects stable existing cell, no neighbor leak")
		p.tick(p.STEP)
		check(p.frame(0)==STATIC_FRAME and p.occupied==[true,true], "reduced mode stays still without changing fish stock")
		steps.pressed.emit()
		check(p.frame(0)==STATIC_FRAME and p.frame(1)==-1, "rejected receipt does not enable neighbor or reset")
		steps.pressed.emit()
		check(p.frame(0)==STATIC_FRAME and p.frame(1)==STATIC_FRAME, "overlapping accepted second-tile receipt preserves two independent lifetimes")
		p.tick(p.STEP*6.1)
		check(p.frame(0)==-1 and p.frame(1)==STATIC_FRAME, "first expires at old deadline while second remains")
		set_motion.call(false)
		check(p.frame(0)==-1 and p.frame(1)==6, "return to normal uses current tick, not restart")
		p.tick(p.STEP*2.01)
		check(p.frame(0)==-1 and p.frame(1)==-1, "second expires at original deadline")
		set_motion.call(true)
		check(p.frame(0)==-1 and p.frame(1)==-1, "toggle on idle creates no receipt")
		steps.pressed.emit()
		check(p.frame(0)==STATIC_FRAME and p.frame(1)==-1 and p.occupied[0], "new nonfinal harvest has static feedback and keeps fish")
		p.tick(p.STEP*0.5)
		steps.pressed.emit()
		check(p.frame(0)==STATIC_FRAME and p.frame(1)==-1 and not p.occupied[0], "new final harvest has static feedback and removes fish")
		var came_from: Dictionary = p.fixture.receipts[5]
		var elapsed: float = p.active[0]
		check(not p.accept(came_from) and p.active[0]==elapsed, "same receipt never restarts or extends static marker")
		reload.pressed.emit()
		check(p.frame(0)==-1 and p.frame(1)==-1 and p.occupied==p.fixture.loaded, "real reload clears active visuals and restores exact occupancy")
		check(not p.accept(came_from) and p.frame(0)==-1, "already seen receipt stays silent after actual reload")
		steps.pressed.emit()
		check(p.frame(0)==-1 and p.frame(1)==-1 and p.occupied==p.fixture.loaded, "failed postload receipt stays silent")
	print("SPLASH_MOTION ", "compact" if compact else "wide", ": ", checks-failed, "/", checks)
	quit(0 if failed==0 else 1)
