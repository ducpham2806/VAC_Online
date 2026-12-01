extends "./check_farm_inventory.gd"

# Use the real controls and dispatcher without requiring a rendered pointer.
func _press(button: Button) -> void:
	var available := button.is_visible_in_tree() and not button.disabled
	_check(available, "Control available: " + button.text)
	if available:
		button.pressed.emit()

func _run() -> void:
	var host = INTEGRATION.instantiate()
	root.add_child(host)
	await process_frame
	await _exercise(host)
	_finish("button signals + loopback", "FARM_POND_MODELS")

func _exercise(host: Node) -> void:
	if not await _enter(host, 1):
		return
	var pond = host.room_view
	var art = pond.art
	var initial: Array = pond.current.board.duplicate(true)
	var stock := int(pond.current.after)
	var mud := int(pond.current.mud)
	for model: Node3D in art.fish_models:
		_check(model.scene_file_path == "res://asset/ca-ro-dong.glb", "Pond slot mounts the perch GLB")
	_check(art.fish_models[0].visible and art.fish_models[0].scale == Vector3.ONE and art.ripples[0].visible,
		"Ready slot shows a full-size fish and ripple")
	_check(art.fish_models[1].visible and art.fish_models[1].scale.x < 1.0 and not art.ripples[1].visible,
		"Growing slot shows a smaller fish without a ripple")
	_check(not art.fish_models[2].visible and not art.ripples[2].visible and pond.harvest_buttons[2].disabled,
		"Unstocked slot hides fish and ripple")
	_press(pond.harvest_buttons[1])
	await _settle(pond)
	_check(pond.current.results == [false] and pond.current.board == initial
		and pond.current.after == stock and pond.current.mud == mud
		and art.fish_models[1].scale.x < 1.0 and not art.ripples[1].visible,
		"Early harvest preserves the growing fish, inventory and mud")

	await _harvest(pond, 0)
	_check(pond.current.board[0].stocked and not pond.current.board[0].mature
		and art.fish_models[0].visible and art.fish_models[0].scale.x < 1.0 and not art.ripples[0].visible
		and pond.current.after == stock + int(pond.current.qty)
		and pond.current.mud == mini(int(pond.current.mudCap), mud + 1),
		"Harvest advances one batch and keeps a smaller fish when more batches remain")
	_press(pond.clock_button)
	await _settle(pond)
	_check(pond.current.board[1].mature and art.fish_models[1].scale == Vector3.ONE
		and art.ripples[1].visible, "Next ready batch grows to full size and shows its ripple")
	if not await _return(host) or not await _open_inventory(host):
		return
	_check(host.inventory_view.snapshot.fish == stock + 1 and host.inventory_view.values.fish.text == str(stock + 1),
		"Shared inventory shows the harvested fish")
