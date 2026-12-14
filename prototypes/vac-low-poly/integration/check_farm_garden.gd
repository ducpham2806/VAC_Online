extends "./check_farm_coop.gd"

func _run() -> void:
	var host = INTEGRATION.instantiate()
	root.add_child(host)
	await process_frame
	var key := "%dx%d" % [root.size.x, root.size.y]
	var farm = host.farm_view
	_press(farm.tabs[0])
	var opened := await _opened(host)
	_check(opened and host.room_index == 0 and host.farm_view == farm and farm.is_visible_in_tree() and farm.camera.current, "Garden tab opens the rice board")
	if not opened:
		_finish(key, "FARM_GARDEN")
		return

	var garden = host.room_view
	var initial: Array = garden.current.board.duplicate(true)
	var stock := int(garden.current.after)
	_check(initial.size() == 2 and initial[0].mature and initial[1].stocked and not initial[1].mature,
		"Board starts with ripe rice and a growing second plot")
	_check(garden.art.gold_stalks[0].visible and garden.art.green_stalks[1].visible,
		"Art distinguishes ripe and growing rice")
	for button: Button in [garden.harvest_buttons[0], garden.harvest_buttons[1], garden.farm_return_button]:
		var height := (root.get_final_transform() * button.size - root.get_final_transform().origin).y
		_check(height >= 44.0 and root.get_visible_rect().encloses(button.get_global_rect()),
			"Harvest and return controls fit with 44px targets")
	await _capture(key + "-vuon-mo.png")

	_press(garden.harvest_buttons[1])
	await _settle(garden)
	_check(garden.current.results == [false] and garden.active.is_empty() and garden.count == 0,
		"Early harvest is rejected without a cue")
	_check(garden.current.after == stock and garden.current.board == initial,
		"Early attempt preserves stock and both plots")

	_press(garden.harvest_buttons[0])
	_check(garden.busy and garden.farm_return_button.disabled, "Return waits for harvest response")
	_press(garden.harvest_buttons[0])
	await _settle(garden)
	var qty := int(garden.current.qty)
	_check(garden.current.results == [true] and qty == 2 and garden.current.after == stock + qty and garden.count == 1,
		"Rapid repeat credits the engine's rice yield once")
	_check(garden.frame(0) >= 0 and garden.frame(1) == -1, "Only plot 1 shows the receipt")
	_check(not garden.current.board[0].stocked and garden.current.board[0].matureAt == null
		and garden.current.board[1] == initial[1] and garden.harvest_buttons[0].disabled,
		"Engine clears plot 1, leaves plot 2 untouched, and disables harvest on bare soil")
	_check(not garden.art.gold_stalks[0].visible and not garden.art.green_stalks[0].visible
		and garden.art.green_stalks[1].visible, "The harvested model switches to bare soil")
	await _capture(key + "-vuon-thu.png")

	var harvested: Array = garden.current.board.duplicate(true)
	_press(garden.farm_return_button)
	await process_frame
	farm = host.farm_view
	_check(farm != null and host.room_view == null and farm.tabs[0].button_pressed, "Return highlights Garden on the square map")
	if farm == null:
		_finish(key, "FARM_GARDEN")
		return
	_click(farm.camera.unproject_position(farm.REGIONS[0]))
	opened = await _opened(host)
	_check(opened and host.room_index == 0, "Clicking the rice plots on the map opens Garden")
	if not opened:
		_finish(key, "FARM_GARDEN")
		return
	garden = host.room_view
	_check(garden.current.after == stock + qty and garden.current.board == harvested
		and garden.active.is_empty() and garden.count == 0, "Re-entry restores stock and plots without replaying a cue")
	await _capture(key + "-vuon-mo-lai.png")
	_press(garden.clock_button)
	await _settle(garden)
	_check(garden.current.board[1].mature and garden.art.gold_stalks[1].visible, "Second plot turns ripe at the engine deadline")
	_press(garden.harvest_buttons[1])
	await _settle(garden)
	_check(garden.frame(0) == -1 and garden.frame(1) >= 0 and garden.current.after == stock + qty + int(garden.current.qty)
		and garden.current.board[0] == harvested[0] and not garden.current.board[1].stocked,
		"Plot 2 credits rice and clears only its own plot")
	_finish(key, "FARM_GARDEN")
