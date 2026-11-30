extends SceneTree
const PREVIEW = preload("res://Preview.tscn")

var checks := 0
var failures := 0

func _initialize() -> void:
	call_deferred("_run")

func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failures += 1
		print("FAIL ", what)

func play(p, npc: int, label: String, seen: int, reduced: bool) -> void:
	check(p.case_index == npc and p.state_index == 0 and p.cue_frame() == -1, label + " starts quiet")
	p.reduce_button.button_pressed = reduced
	check(p.reduced == reduced, label + " real reduced-motion checkbutton state")
	p.step_button.pressed.emit()
	check(p.current.key == "ready" and p.current.stock == 2 and p.cue_frame() == -1, label + " harvest stays quiet")
	var first_day := int(p.current.day)
	p.step_button.pressed.emit()
	check(p.current.key == "first" and p.current.day == first_day and p.current.stock == 1 and p.current.points == 80, label + " first receipt keeps stock/points")
	check(p.cue_frame() == (-1 if seen > 0 else (2 if reduced else 0)) and p.cue_starts == (seen + 1 if seen == 0 else seen), label + " first receipt effect gate")
	if seen == 0:
		p.advance(0.18)
		check(p.cue_frame() == 2, label + " frame at 180 ms")
		p.advance(0.55)
		check(p.cue_frame() == -1, label + " gone after 720 ms")
	p.restore_button.pressed.emit()
	check(p.current.stock == 1 and p.current.points == 80 and p.cue_frame() == -1, label + " restore is quiet")
	p.step_button.pressed.emit()
	check(p.current.key == "repeat" and not p.current.ok and p.cue_frame() == -1, label + " rejected same-day receipt quiet")
	p.step_button.pressed.emit()
	check(p.current.key == "restore" and p.cue_frame() == -1, label + " saved snapshot quiet")
	p.step_button.pressed.emit()
	check(p.current.key == "next" and p.current.day == first_day + 1 and p.current.stock == 0 and p.current.points == 160, label + " next receipt keeps stock/points")
	check(p.cue_frame() == (-1 if seen > 0 else (2 if reduced else 0)) and p.cue_starts == (2 if seen == 0 else seen), label + " next receipt effect gate")
	p.step_button.pressed.emit()
	check(p.current.key == "after" and p.step_button.disabled and p.cue_frame() == -1, label + " final snapshot quiet")

func _run() -> void:
	var wide := "--compact" not in OS.get_cmdline_user_args()
	var reduced := not wide
	var p = PREVIEW.instantiate()
	root.add_child(p)
	p.set_process(false)
	check(p.cue_starts == 0, "fresh scene watermark starts empty")
	play(p, 0, "first Bác Bảy", 0, reduced)

	# The two NPCs both use the same fake day values. One NPC must not suppress the other.
	p.target_button.pressed.emit()
	# Track total starts separately so the first receipt for the second NPC can be checked.
	p.step_button.pressed.emit()
	p.step_button.pressed.emit()
	check(p.case_index == 1 and p.current.key == "first" and p.cue_starts == 3 and p.cue_frame() == (2 if reduced else 0), "Cô Hương first receipt still fires same fake date")
	p.step_button.pressed.emit()
	p.step_button.pressed.emit()
	p.step_button.pressed.emit()
	check(p.current.key == "next" and p.cue_starts == 4 and p.cue_frame() == (2 if reduced else 0), "Cô Hương next date still fires")
	# Switch while the previous effect is still active.
	p.target_button.pressed.emit()
	check(p.cue_frame() == -1 and p.case_index == 0 and p.cue_starts == 4, "switch cancels old effect without changing count")
	play(p, 0, "revisit Bác Bảy", 4, reduced)
	p.target_button.pressed.emit()
	play(p, 1, "revisit Cô Hương", 4, reduced)
	check(p.cue_starts == 4, "only four fresh fixture receipts started in session")

	var fresh = PREVIEW.instantiate()
	root.add_child(fresh)
	fresh.set_process(false)
	fresh.step_button.pressed.emit()
	fresh.step_button.pressed.emit()
	check(fresh.cue_starts == 1 and fresh.cue_frame() == 0, "new scene resets only presentation memory")
	print("GIFT_REVISIT %s: %d/%d" % ["wide" if wide else "compact", checks-failures, checks])
	quit(1 if failures else 0)
