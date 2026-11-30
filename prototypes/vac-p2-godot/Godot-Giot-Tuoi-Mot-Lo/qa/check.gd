extends SceneTree

var passed := 0
var failed := 0
func check(ok: bool, label: String) -> void:
	passed += int(ok)
	failed += int(not ok)
	print(("PASS " if ok else "FAIL ") + label)

func _initialize() -> void:
	call_deferred("_test")

func _test() -> void:
	var scene := (load(ProjectSettings.get_setting("application/run/main_scene")) as PackedScene).instantiate()
	root.add_child(scene)
	var a: String = scene.fixture.cells[0]
	var b: String = scene.fixture.cells[1]
	var fx_a: Node2D = scene.water[a]
	var fx_b: Node2D = scene.water[b]
	var ap: AnimationPlayer = fx_a.get_node("Player")
	var bp: AnimationPlayer = fx_b.get_node("Player")
	check(scene.phase == 0 and not scene.water_batch.disabled and scene.reopen.disabled and scene.repair.disabled, "entry enables only proper stage")
	check(scene.plots[a].texture == scene.DRY and scene.plots[b].texture == scene.DRY and not fx_a.visible and not fx_b.visible, "both dry, neither cue on entry")
	scene.water_batch.pressed.emit()
	check(scene.phase == 1 and scene.accepted == [a] and fx_a.visible and ap.is_playing() and not fx_b.visible, "mixed batch only accepted A plays")
	check(scene.plots[a].texture == scene.WET and scene.plots[b].texture == scene.DRY and not scene.reopen.disabled, "A soil wet, rejected B dry")
	ap.seek(0.42, true)
	check(fx_a.frame_id == 5 and not fx_b.visible, "reuse native 10-frame movement")
	scene.reopen.pressed.emit()
	check(scene.phase == 2 and not fx_a.visible and not fx_b.visible and not ap.is_playing(), "open restores without replay, stops in-flight cue")
	check(scene.plots[a].texture == scene.WET and scene.plots[b].texture == scene.DRY, "open retains authoritative soil")
	scene.repair.pressed.emit()
	check(scene.phase == 3 and scene.accepted == [a] and not fx_a.visible and not fx_b.visible and not scene.water_batch.disabled, "repair response never plays water")
	scene.reduced.button_pressed = true
	scene.water_batch.pressed.emit()
	check(scene.phase == 4 and scene.accepted == [a,b] and not fx_a.visible and fx_b.visible and not bp.is_playing() and fx_b.frame_id == 6, "post repair only B gets fixed glyph")
	check(scene.plots[a].texture == scene.WET and scene.plots[b].texture == scene.WET, "second receipt leaves both soil tiles wet")
	await create_timer(0.10).timeout
	check(fx_b.frame_id == 6 and fx_b.visible, "reduced motion does not change frame")
	await create_timer(0.80).timeout
	check(not fx_b.visible, "static cue still expires")
	scene.water_batch.pressed.emit()
	check(not fx_a.visible and not fx_b.visible and scene.accepted == [a,b], "repeat response does not relight either cue")
	root.remove_child(scene)
	scene.free()
	print("RESULT %d/%d" % [passed, passed+failed])
	quit(int(failed != 0))
