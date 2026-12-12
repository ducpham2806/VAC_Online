extends "./check_farm_htx.gd"

func _settle_inventory(view: CanvasLayer) -> void:
	var deadline := Time.get_ticks_msec() + 5500
	while view.busy and Time.get_ticks_msec() < deadline:
		await process_frame
	_check(not view.busy, "Inventory request completed")

func _open_inventory(host: Node) -> bool:
	_press(host.farm_view.inventory_button)
	await process_frame
	var opened: bool = host.inventory_view != null and host.room_view == null
	_check(opened, "Inventory opens as an overlay on the map")
	if opened:
		await _settle_inventory(host.inventory_view)
	return opened

func _close_inventory(host: Node) -> void:
	_press(host.inventory_view.close_button)
	await process_frame
	_check(host.inventory_view == null and host.farm_view.process_mode == Node.PROCESS_MODE_INHERIT,
		"Close restores map input")

func _run() -> void:
	var host = INTEGRATION.instantiate()
	root.add_child(host)
	await process_frame
	var key := "%dx%d" % [root.size.x, root.size.y]
	if not await _open_inventory(host):
		_finish(key, "FARM_INVENTORY")
		return
	var view = host.inventory_view
	var farm = host.farm_view
	_check(view.snapshot.rice == 0 and view.snapshot.fish == 0 and view.snapshot.eggs == 0
		and view.snapshot.cookedRice == 0 and view.snapshot.wallet == 0 and view.snapshot.stamina <= view.snapshot.maxStamina,
		"Initial server balances and stamina are visible")
	await process_frame
	for crop in ["greens", "corn", "onion", "mustard"]:
		var count: Label = view.values[crop]
		_check(count.text == "0" and count.is_visible_in_tree() and root.get_visible_rect().encloses(count.get_global_rect()),
			"Visible zero for " + crop)
	var bounds: Rect2 = view.close_button.get_global_rect()
	_check(bounds.size.y >= 44.0 and root.get_visible_rect().encloses(bounds), "Close button fits at both sizes")
	_press(farm.tabs[3])
	await process_frame
	_check(host.farm_view == farm and host.inventory_view == view and host.room_view == null,
		"Overlay shields map controls from clicks")
	await _close_inventory(host)

	var port := OS.get_environment("VAC_P2_EGGS_PORT")
	OS.set_environment("VAC_P2_EGGS_PORT", "1")
	var opened := await _open_inventory(host)
	OS.set_environment("VAC_P2_EGGS_PORT", port)
	if not opened:
		_finish(key, "FARM_INVENTORY")
		return
	view = host.inventory_view
	_check(view.snapshot.is_empty() and view.retry_button.visible and view.values.values().all(func(label: Label) -> bool: return label.text == "—"),
		"Read failure shows retry without fabricating balances")
	_press(view.retry_button)
	await _settle_inventory(view)
	_check(view.snapshot.rice == 0 and not view.retry_button.visible, "Retry reads the same farm")
	await _close_inventory(host)

	for index in [0, 1, 2]:
		if not await _enter(host, index):
			_finish(key, "FARM_INVENTORY")
			return
		await _harvest(host.room_view, 0)
		if not await _return(host):
			_finish(key, "FARM_INVENTORY")
			return
	if not await _open_inventory(host):
		_finish(key, "FARM_INVENTORY")
		return
	view = host.inventory_view
	_check(view.snapshot.rice == 2 and view.snapshot.fish == 1 and view.snapshot.eggs == 1 and view.snapshot.wallet == 0,
		"Inventory displays all three harvests")
	_check(view.values.rice.text == "2" and view.values.fish.text == "1" and view.values.eggs.text == "1",
		"Counts appear on their own rows")
	await _close_inventory(host)
	if not await _enter(host, 3):
		_finish(key, "FARM_INVENTORY")
		return
	var htx = host.room_view
	var fish_order: Dictionary = htx.board_snapshot.board[1]
	_press(htx.delivery_buttons[1])
	await _settle(htx)
	_check(htx.board_snapshot.ok, "Fish order succeeds")
	if not await _return(host) or not await _open_inventory(host):
		_finish(key, "FARM_INVENTORY")
		return
	view = host.inventory_view
	_check(view.snapshot.fish == 0 and view.snapshot.rice == 2 and view.snapshot.eggs == 1
		and view.snapshot.wallet == int(fish_order.reward) and view.values.wallet.text == str(int(fish_order.reward)),
		"Reopened inventory reflects the HTX debit and engine reward")
	_check(host.farm_view.tabs[3].button_pressed and not host.farm_view.tabs[0].button_pressed,
		"Opening inventory preserves the single selected map tab")
	await _capture(key + "-kho.png")
	_finish(key, "FARM_INVENTORY")
