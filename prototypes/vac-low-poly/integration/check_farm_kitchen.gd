extends "./check_farm_inventory.gd"

func _run() -> void:
	var host = INTEGRATION.instantiate()
	root.add_child(host)
	await process_frame
	var key := "%dx%d" % [root.size.x, root.size.y]
	var model: Node = host.farm_view.get_node_or_null("KitchenSet")
	_check(model != null and model.scene_file_path == "res://art/KitchenSet.tscn", "Map uses the shared kitchen")
	if not await _enter(host, 4):
		_finish(key, "FARM_KITCHEN")
		return
	var kitchen = host.room_view
	var start: Dictionary = kitchen.snapshot.duplicate(true)
	_check(start.state == "idle" and start.rice == 0 and start.cookedRice == 0 and start.riceCost > 0,
		"Repaired kitchen reads the empty shared inventory and the catalog recipe")
	_check(not kitchen.art.steam.visible and not kitchen.art.bowl.visible, "Idle kitchen has no cooking effect")
	_press(kitchen.cook_button)
	await _settle(kitchen)
	_check(not kitchen.snapshot.ok and "thiếu" in kitchen.feedback.text and kitchen.snapshot.state == "idle",
		"Engine rejects cooking without rice")
	_check(kitchen.snapshot.rice == 0 and kitchen.snapshot.cookedRice == 0 and kitchen.snapshot.readyAt == null,
		"Rejected cook keeps both balances and does not start a job")

	if not await _return(host) or not await _enter(host, 0):
		_finish(key, "FARM_KITCHEN")
		return
	var garden = host.room_view
	await _harvest(garden, 0)
	_press(garden.clock_button)
	await _settle(garden)
	await _harvest(garden, 1)
	var harvested := int(garden.current.after)
	if not await _return(host) or not await _open_inventory(host):
		_finish(key, "FARM_KITCHEN")
		return
	_check(host.inventory_view.snapshot.rice == harvested and host.inventory_view.snapshot.cookedRice == 0,
		"Rice comes from Garden via the same Inventory snapshot")
	await _close_inventory(host)

	var farm = host.farm_view
	_click(farm.camera.unproject_position(farm.KITCHEN_ORIGIN + Vector3.UP * 0.70))
	var opened := await _opened(host)
	_check(opened and host.room_index == 4, "Clicking the map kitchen opens it")
	if not opened:
		_finish(key, "FARM_KITCHEN")
		return
	kitchen = host.room_view
	var recipe_cost := int(kitchen.snapshot.riceCost)
	_check(kitchen.snapshot.rice == harvested and harvested >= recipe_cost, "Kitchen sees enough harvested rice")
	await process_frame
	for button: Button in [kitchen.cook_button, kitchen.farm_return_button]:
		var height := (root.get_final_transform() * button.size - root.get_final_transform().origin).y
		_check(height >= 44.0 and root.get_visible_rect().encloses(button.get_global_rect()), "Cook and return controls fit")
	_press(kitchen.cook_button)
	_check(kitchen.busy and kitchen.farm_return_button.disabled, "Return waits for the cook response")
	_press(kitchen.cook_button)
	await _settle(kitchen)
	var ready_at := int(kitchen.snapshot.readyAt)
	_check(kitchen.snapshot.ok and kitchen.snapshot.state == "cooking" and ready_at > int(kitchen.snapshot.at),
		"Engine starts a timed batch")
	_check(kitchen.snapshot.rice == harvested - recipe_cost and kitchen.snapshot.cookedRice == 0
		and kitchen.art.steam.visible and not kitchen.art.bowl.visible, "Charges once and shows cooking without crediting a meal")
	_check(kitchen.art.cooking_pot.visible and not kitchen.art.pot.visible and kitchen.art.fire.visible
		and not kitchen.art.soup.visible and kitchen.art.is_processing(), "Cooking uses only the moving pot")
	await _capture(key + "-bep-dang-nau.png")
	_press(kitchen.motion_button)
	await process_frame
	_check(kitchen.art.pot.visible and not kitchen.art.cooking_pot.visible and kitchen.art.steam.visible
		and kitchen.art.steam.frame == 2 and not kitchen.art.is_processing() and kitchen.snapshot.readyAt == ready_at, "Reduced motion freezes steam and lid")
	_press(kitchen.motion_button)
	await process_frame
	_check(kitchen.art.is_processing() and kitchen.art.cooking_pot.visible, "Resume the lid without restarting the batch")
	if not await _return(host) or not await _enter(host, 4):
		_finish(key, "FARM_KITCHEN")
		return
	kitchen = host.room_view
	_check(kitchen.snapshot.state == "cooking" and int(kitchen.snapshot.readyAt) == ready_at
		and kitchen.snapshot.rice == harvested - recipe_cost, "Re-entry restores the same pending job")
	_press(kitchen.collect_button)
	await _settle(kitchen)
	_check(not kitchen.snapshot.ok and kitchen.snapshot.state == "cooking" and kitchen.snapshot.cookedRice == 0,
		"Collecting early does not create a meal")
	_press(kitchen.clock_button)
	await _settle(kitchen)
	_check(kitchen.snapshot.state == "ready" and int(kitchen.snapshot.at) == ready_at
		and not kitchen.art.steam.visible and kitchen.art.bowl.visible, "Fixture clock reaches the engine deadline and the bowl appears")
	_check(not kitchen.art.fire.visible and not kitchen.art.soup.visible and kitchen.art.pot.visible
		and kitchen.collect_button.text == "Nhận cơm", "Ready rice only, closed lid and fire out")
	await _capture(key + "-bep-da-chin.png")
	_press(kitchen.collect_button)
	_press(kitchen.collect_button)
	await _settle(kitchen)
	_check(kitchen.snapshot.ok and kitchen.snapshot.state == "idle" and kitchen.snapshot.readyAt == null
		and kitchen.snapshot.cookedRice == 1 and kitchen.snapshot.rice == harvested - recipe_cost,
		"Collect credits one meal and frees the kitchen without charging rice again")
	_check("Cơm Trắng" in kitchen.feedback.text and "🍽" not in kitchen.feedback.text, "Readable receipt for rice")
	if not await _return(host) or not await _open_inventory(host):
		_finish(key, "FARM_KITCHEN")
		return
	_check(host.inventory_view.snapshot.cookedRice == 1 and host.inventory_view.snapshot.rice == harvested - recipe_cost,
		"Inventory shows the meal and remaining rice")
	await _capture(key + "-bep-kho.png")
	_finish(key, "FARM_KITCHEN")
