extends "./check_farm_coop.gd"

func _enter(host: Node, index: int) -> bool:
	_press(host.farm_view.tabs[index])
	var opened: bool = await _opened(host) and host.room_index == index
	_check(opened, "Opens area " + str(index))
	return opened

func _return(host: Node) -> bool:
	_press(host.room_view.farm_return_button)
	await process_frame
	var returned: bool = host.farm_view != null and host.room_view == null
	_check(returned, "Returns to the map")
	return returned

func _harvest(room: Node, slot: int) -> void:
	_press(room.harvest_buttons[slot])
	await _settle(room)
	_check(room.current.results == [true], "Engine accepts harvest on the selected slot")

func _run() -> void:
	var host = INTEGRATION.instantiate()
	root.add_child(host)
	await process_frame
	var key := "%dx%d" % [root.size.x, root.size.y]
	if not await _enter(host, 3):
		_finish(key, "FARM_HTX")
		return

	var htx = host.room_view
	var initial: Dictionary = htx.board_snapshot.duplicate(true)
	_check(initial.rice == 0 and initial.fish == 0 and initial.eggs == 0 and initial.board.size() == 3,
		"The board starts with three orders and an empty harvest inventory")
	for button: Button in htx.delivery_buttons + [htx.farm_return_button]:
		var height := (root.get_final_transform() * button.size - root.get_final_transform().origin).y
		_check(height >= 44.0 and root.get_visible_rect().encloses(button.get_global_rect()),
			"HTX buttons fit with a 44px target")
	_press(htx.delivery_buttons[0])
	await _settle(htx)
	_check(not htx.board_snapshot.ok and htx.active_slot == -1 and htx.starts == 0 and "thiếu" in htx.caption.text,
		"Missing inventory shows a rejection without a stamp")
	_check(htx.board_snapshot.board == initial.board and htx.wallet == initial.wallet
		and htx.board_snapshot.xp == initial.xp, "Rejection preserves board, gold and XP")

	if not await _return(host) or not await _enter(host, 0):
		_finish(key, "FARM_HTX")
		return
	var room = host.room_view
	await _harvest(room, 0)
	_press(room.clock_button)
	await _settle(room)
	await _harvest(room, 1)
	var harvested_rice := int(room.current.after)
	if not await _return(host) or not await _enter(host, 1):
		_finish(key, "FARM_HTX")
		return
	room = host.room_view
	await _harvest(room, 0)
	var harvested_fish := int(room.current.after)
	if not await _return(host) or not await _enter(host, 2):
		_finish(key, "FARM_HTX")
		return
	room = host.room_view
	await _harvest(room, 0)
	var harvested_eggs := int(room.current.after)

	if not await _return(host):
		_finish(key, "FARM_HTX")
		return
	var farm = host.farm_view
	_click(farm.camera.unproject_position(farm.HTX_ORIGIN + Vector3.UP * 0.82))
	var opened := await _opened(host)
	_check(opened and host.room_index == 3, "Clicking the HTX stall opens the board")
	if not opened:
		_finish(key, "FARM_HTX")
		return
	htx = host.room_view
	var stocked: Dictionary = htx.board_snapshot.duplicate(true)
	_check(stocked.rice == harvested_rice and stocked.fish == harvested_fish and stocked.eggs == harvested_eggs
		and stocked.board[0].lines[0].have == harvested_rice and stocked.board[1].lines[0].have == harvested_fish
		and stocked.board[2].lines[0].have == harvested_eggs, "HTX sees the products harvested in all three areas")
	await _capture(key + "-htx-du-hang.png")

	_press(htx.delivery_buttons[0])
	_check(htx.busy and htx.farm_return_button.disabled, "Return waits for order response")
	_press(htx.delivery_buttons[0])
	await _settle(htx)
	var delivered: Dictionary = htx.board_snapshot.duplicate(true)
	var rice_order: Dictionary = stocked.board[0]
	_check(htx.active_slot == 0 and htx.stamped_id == int(rice_order.id) and htx.starts == 1,
		"The accepted receipt stamps only the delivered order once")
	_check(delivered.rice == stocked.rice - int(rice_order.lines[0].qty)
		and delivered.fish == stocked.fish and delivered.eggs == stocked.eggs,
		"Delivery consumes only rice from the shared inventory")
	_check(delivered.wallet == stocked.wallet + int(rice_order.reward) and delivered.xp == stocked.xp + int(rice_order.xp)
		and delivered.board[0].id != rice_order.id, "Exact gold and XP payout, with a replacement order")
	await _capture(key + "-htx-da-giao.png")

	if not await _return(host) or not await _enter(host, 3):
		_finish(key, "FARM_HTX")
		return
	htx = host.room_view
	_check(htx.board_snapshot.board == delivered.board and htx.wallet == int(delivered.wallet)
		and htx.rice_stock == int(delivered.rice) and htx.active_slot == -1 and htx.starts == 0,
		"Re-entry keeps inventory, gold and the replacement without replaying the stamp")
	for slot in [1, 2]:
		var prior: Dictionary = htx.board_snapshot.duplicate(true)
		var order: Dictionary = prior.board[slot]
		_press(htx.delivery_buttons[slot])
		await _settle(htx)
		_check(htx.board_snapshot.ok and htx.active_slot == slot and htx.wallet == int(prior.wallet) + int(order.reward),
			"Fish and egg orders use the same delivery engine")
	_check(htx.board_snapshot.fish == 0 and htx.board_snapshot.eggs == 0,
		"Fish and egg deliveries deplete exactly the harvested goods")
	var remaining := int(htx.rice_stock)
	if not await _return(host) or not await _enter(host, 0):
		_finish(key, "FARM_HTX")
		return
	_check(host.room_view.current.after == remaining, "Garden reads the same rice balance after HTX delivery")
	_finish(key, "FARM_HTX")
