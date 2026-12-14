extends "./check_farm_coop.gd"

func _run() -> void:
	var host = INTEGRATION.instantiate()
	root.add_child(host)
	await process_frame
	var key := "%dx%d" % [root.size.x, root.size.y]
	var farm = host.farm_view
	_press(farm.tabs[1])
	var opened := await _opened(host)
	_check(opened and host.room_index == 1 and host.farm_view == farm and farm.is_visible_in_tree() and farm.camera.current, "Ao opens the fish board")
	if not opened:
		_finish(key, "FARM_POND")
		return

	var pond = host.room_view
	var initial: Array = pond.current.board.duplicate(true)
	var stock := int(pond.current.after)
	var mud := int(pond.current.mud)
	var cap := int(pond.current.mudCap)
	_check(initial.size() == 3 and initial[0].mature and not initial[1].mature and not initial[2].stocked,
		"Board shows a ready fish, a later batch, and an empty slot")
	_check(pond.art.ripples[0].visible and not pond.art.ripples[1].visible and not pond.art.fish_models[2].visible,
		"Pond geometry reflects readiness and stocking")
	_check(pond.harvest_buttons[2].disabled and pond.mud_label.text == "Bùn ao: %d/%d" % [mud, cap],
		"Empty slot cannot submit and mud is visible")
	for button: Button in pond.harvest_buttons:
		var height := (root.get_final_transform() * button.size - root.get_final_transform().origin).y
		_check(height >= 44.0 and root.get_visible_rect().encloses(button.get_global_rect()),
			"Each harvest target fits with a 44px height")
	await _capture(key + "-ao-mo.png")

	_press(pond.harvest_buttons[1])
	await _settle(pond)
	_check(pond.current.results == [false] and pond.active.is_empty() and pond.count == 0,
		"Early fish harvest is rejected without a cue")
	_check(pond.current.after == stock and pond.current.mud == mud and pond.current.board == initial,
		"Early attempt changes no stock, mud, or schedule")

	_press(pond.harvest_buttons[0])
	_check(pond.busy and pond.farm_return_button.disabled, "Return waits until harvest response")
	_press(pond.harvest_buttons[0])
	await _settle(pond)
	var qty := int(pond.current.qty)
	_check(pond.current.results == [true] and qty == 1 and pond.current.after == stock + qty and pond.count == 1,
		"Repeated input credits the catalog quantity exactly once")
	_check(pond.frame(0) >= 0 and pond.frame(1) == -1 and pond.frame(2) == -1 and not pond.art.ripples[0].visible,
		"Only the harvested slot shows a cue and loses its readiness ripple")
	_check(pond.current.mud == mini(cap, mud + 1) and pond.current.board[0].matureAt > pond.current.at
		and pond.current.board[0].cycles == initial[0].cycles - 1 and pond.current.board[1] == initial[1],
		"Engine advances the correct fish batch and mud")
	await _capture(key + "-ao-thu.png")
	var harvested: Array = pond.current.board.duplicate(true)
	_press(pond.farm_return_button)
	await process_frame
	farm = host.farm_view
	_check(farm != null and host.room_view == null and farm.tabs[1].button_pressed, "Return highlights Ao on the map")
	if farm == null:
		_finish(key, "FARM_POND")
		return
	# A swimming fish now has its own action. Open the overview on clear water.
	_click(farm.camera.unproject_position(farm.fish[0].position))
	await process_frame
	var picker = host.work_view
	_check(picker != null and picker.tile_id == "P25_8", "Tap the first swimming fish")
	if picker == null:
		_finish(key, "FARM_POND")
		return
	var deadline := Time.get_ticks_msec() + 5500
	while picker.busy and Time.get_ticks_msec() < deadline:
		await process_frame
	_press(picker.close)
	await process_frame
	_click(farm.camera.unproject_position(Vector3(3.58, .21, 3.23)))
	opened = await _opened(host)
	_check(opened and host.room_index == 1, "Clicking the pond on the map opens Ao")
	if not opened:
		_finish(key, "FARM_POND")
		return
	pond = host.room_view
	_check(pond.current.after == stock + qty and pond.current.mud == mini(cap, mud + 1) and pond.current.board == harvested
		and pond.active.is_empty() and pond.count == 0, "Re-entry preserves stock, mud, schedules, and stays quiet")
	await _capture(key + "-ao-mo-lai.png")
	_press(pond.clock_button)
	await _settle(pond)
	var first_ready: Dictionary = pond.current.board[0].duplicate(true)
	_check(pond.current.board[1].mature, "The fixture clock reaches the second fish batch")
	_press(pond.harvest_buttons[1])
	await _settle(pond)
	_check(pond.frame(0) == -1 and pond.frame(1) >= 0 and pond.current.after == stock + qty + int(pond.current.qty)
		and pond.current.mud == mini(cap, mud + 2) and pond.current.board[0] == first_ready,
		"Slot 2 can also yield fish while preserving slot 1")
	_press(pond.farm_return_button)
	await process_frame
	farm = host.farm_view
	_press(farm.tabs[2])
	opened = await _opened(host)
	_check(opened and host.room_index == 2 and host.room_view.current.after == 0
		and host.room_view.current.board.size() == 2, "Coop is accessible and fish did not alter the egg inventory")
	_finish(key, "FARM_POND")
