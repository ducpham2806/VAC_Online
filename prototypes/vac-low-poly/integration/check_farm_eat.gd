extends "./check_farm_inventory.gd"

func _run() -> void:
	var host = INTEGRATION.instantiate()
	root.add_child(host)
	await process_frame
	var key := "%dx%d" % [root.size.x, root.size.y]
	var full := OS.get_environment("VAC_P2_EAT_FIXTURE") == "full"
	var suite := "FARM_EAT_FULL" if full else "FARM_EAT"
	if not await _open_inventory(host):
		_finish(key, suite)
		return
	var view = host.inventory_view
	_check(view.snapshot.cookedRice == 0 and view.eat_button.disabled and view.stamina_label.text.begins_with("Thể lực: "),
		"Empty inventory displays stamina and cannot eat")
	await _close_inventory(host)

	if not await _enter(host, 0):
		_finish(key, suite)
		return
	var garden = host.room_view
	await _harvest(garden, 0)
	_press(garden.clock_button)
	await _settle(garden)
	await _harvest(garden, 1)
	if not await _return(host) or not await _enter(host, 4):
		_finish(key, suite)
		return
	var kitchen = host.room_view
	_press(kitchen.cook_button)
	await _settle(kitchen)
	_check(kitchen.snapshot.state == "cooking", "Starts the meal using the harvested rice")
	_press(kitchen.clock_button)
	await _settle(kitchen)
	_press(kitchen.collect_button)
	await _settle(kitchen)
	_check(kitchen.snapshot.cookedRice == 1, "Receives one meal in the same inventory")
	if not await _return(host) or not await _open_inventory(host):
		_finish(key, suite)
		return
	view = host.inventory_view
	var before: Dictionary = view.snapshot.duplicate(true)
	var bounds: Rect2 = view.eat_button.get_global_rect()
	_check(before.cookedRice == 1 and not view.eat_button.disabled and bounds.size.y >= 44.0
		and root.get_visible_rect().encloses(bounds), "Meal renders with a usable eat button at this size")
	_check((before.stamina == before.maxStamina) == full, "Fixture supplies the intended stamina state")

	_press(view.eat_button)
	_check(view.busy and view.eat_button.disabled and view.close_button.disabled, "While eating only one request is submitted")
	_press(view.eat_button)
	await _settle_inventory(view)
	var expected := int(before.maxStamina - before.stamina)
	_check(view.snapshot.stamina == before.maxStamina and view.last_eat.gained == expected
		and view.snapshot.cookedRice == (1 if full else 0), "Recovery caps at max and consumes food only on success")
	_check(view.last_eat.ok != full and ("đầy" in view.status.text if full else "+%d thể lực" % expected in view.status.text),
		"Shows the engine refusal or the actual recovery")
	_check(view.snapshot.rice == before.rice and view.snapshot.wallet == before.wallet and view.snapshot.fish == before.fish
		and view.snapshot.eggs == before.eggs, "Eating only changes the meal count and stamina")
	await _capture(key + ("-an-com-day.png" if full else "-an-com.png"))

	var after: Dictionary = view.snapshot.duplicate(true)
	await _close_inventory(host)
	if not await _open_inventory(host):
		_finish(key, suite)
		return
	view = host.inventory_view
	_check(view.snapshot == after and view.last_eat.is_empty() and view.status.text.is_empty(),
		"Reopen preserves balances without replaying the receipt")
	_finish(key, suite)
