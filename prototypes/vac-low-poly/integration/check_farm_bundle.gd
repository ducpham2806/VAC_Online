extends "./check_farm_inventory.gd"

func _wait_work(view: CanvasLayer) -> void:
	var deadline := Time.get_ticks_msec() + 5500
	while view.busy and Time.get_ticks_msec() < deadline:
		await process_frame
	_check(not view.busy, "Work dispatcher responds")

func _open_work(host: Node) -> bool:
	_press(host.farm_view.work_button)
	await process_frame
	var opened: bool = host.work_view != null
	_check(opened, "Opens farm work from the map")
	if opened:
		await _wait_work(host.work_view)
		opened = host.work_view.snapshot.has("fields")
		_check(opened, "Work board loaded farm fields")
	return opened

func _select(view: CanvasLayer, id: String, prefix := false) -> bool:
	for group in view.snapshot.groups.size():
		var jobs: Array = view.snapshot.groups[group].jobs
		for index in jobs.size():
			var key: String = jobs[index].id
			if key != id and not (prefix and key.begins_with(id)):
				continue
			view.group_select.select(group)
			view.group_select.item_selected.emit(group)
			view.job_select.select(index)
			view.job_select.item_selected.emit(index)
			return true
	return false

func _perform(view: CanvasLayer, expected_confirmation := "") -> bool:
	await process_frame
	var before: Dictionary = view.snapshot.duplicate(true)
	_press(view.run)
	if not expected_confirmation.is_empty():
		var waiting: bool = view.pending_confirm == expected_confirmation and not view.busy and view.run.text == "Xác nhận"
		_check(waiting, "First press previews and waits for " + expected_confirmation)
		_check(view.snapshot == before, "First press preserves all balances and plots")
		if not waiting:
			await _wait_work(view)
			return false
		_press(view.run)
	elif not view.pending_confirm.is_empty():
		_check(false, "Unexpected confirmation for ordinary work")
		return false
	await _wait_work(view)
	return view.last_ok

func _job(view: CanvasLayer, id: String, succeed := true, prefix := false) -> void:
	var found := _select(view, id, prefix)
	_check(found, "Offers work " + id)
	if found:
		var required := id if id.begins_with("repair:") or id.begins_with("reclaim:") else ""
		var accepted := await _perform(view, required)
		_check(accepted == succeed, "Expected result for " + id + " · " + view.feedback.text)

func _stock(view: CanvasLayer, id: String) -> int:
	for ingredient in view.snapshot.ingredients:
		if ingredient.id == id:
			return int(ingredient.have)
	return 0

func _finger(life, id: int, pos: Vector2, down: bool) -> void:
	var event := InputEventScreenTouch.new()
	event.index = id
	event.position = pos
	event.pressed = down
	life._input(event)

func _move_finger(life, id: int, pos: Vector2) -> void:
	var event := InputEventScreenDrag.new()
	event.index = id
	event.position = pos
	life._input(event)

func _gestures(farm) -> void:
	var life = farm.life
	var center := root.get_visible_rect().size * 0.5
	var anchor: Vector3 = farm.camera.project_ray_origin(center)
	_finger(life, 3, center - Vector2(60,0), true)
	_finger(life, 7, center + Vector2(60,0), true)
	_move_finger(life, 7, center + Vector2(120,0))
	_check(is_equal_approx(life.zoom, 1.5), "Pinch scales with finger separation")
	var projected: Vector2 = farm.camera.unproject_position(anchor)
	_check(projected.distance_to(center + Vector2(30,0)) < 1.0, "Pinch follows the moving center")
	_finger(life, 3, center - Vector2(60,0), false)
	_move_finger(life, 7, center + Vector2(145,10))
	_check(farm.camera.unproject_position(anchor).distance_to(projected + Vector2(25,10)) < 1.0,
		"Remaining finger continues the pan")
	_finger(life, 7, center + Vector2(145,10), false)
	var release := InputEventMouseButton.new()
	release.button_index = MOUSE_BUTTON_LEFT
	life._input(release)
	_check(life.fingers.is_empty() and not life.pinching and not life.dragging, "Last release ends pinch")
	_finger(life, 2, Vector2(center.x, center.y * 2 - 35), true)
	_check(life.fingers.is_empty(), "Dock touches cannot start a pinch")
	_finger(life, 2, Vector2(center.x, center.y * 2 - 35), false)
	life._camera_button("1×")

func _check_trail(host, farm) -> void:
	var life = farm.life
	var plots: Array = farm.last_crops
	var start: Vector2 = farm.camera.unproject_position(farm.plot_position(plots[3]))
	var end: Vector2 = farm.camera.unproject_position(farm.plot_position(plots[5]))
	var press := InputEventMouseButton.new()
	press.button_index = MOUSE_BUTTON_LEFT
	press.pressed = true
	press.position = start
	life.begin(press)
	life.hold_at = 1
	life._hold_plot()
	life._trace(end)
	life._trace(start)
	life._trace(farm.camera.unproject_position(farm.plot_position(plots[0])))
	_check(life.trail == [plots[3].id, plots[4].id, plots[5].id],
		"Fast swipe selects in order, ignoring duplicates and ripe rice")
	press.pressed = false
	life._input(press)
	await process_frame
	var board = host.work_view
	if board == null:
		_check(false, "Drag opens a quote")
		return
	await _wait_work(board)
	_check(board.jobs_left.size() == 3 and life.trail.is_empty(), "Quote retains the selected beds")
	var price: int = board.snapshot.seedPrices[board.selected_job().id.get_slice(":", 2)]
	board.snapshot.gold = price * 2
	board._choose_plot(0)
	_check(board.run.disabled, "Cannot afford the entire queue")
	board.snapshot.gold = price * 3
	board._choose_plot(0)
	_check(not board.run.disabled, "Exactly enough for all three")
	_press(board.close)
	await process_frame

func _run() -> void:
	var host = INTEGRATION.instantiate()
	root.add_child(host)
	await process_frame
	var key := "%dx%d" % [root.size.x, root.size.y]
	var farm = host.farm_view
	var deadline := Time.get_ticks_msec() + 5500
	while farm.last_crops.is_empty() and Time.get_ticks_msec() < deadline:
		await process_frame
	_check(farm.last_crops.size() == 6, "Six original plots")
	if farm.last_crops.is_empty():
		_finish(key, "FARM_BUNDLE")
		return
	_gestures(farm)
	await _check_trail(host, farm)
	_press(farm.life.notices[1])
	await process_frame
	var pond_picker = host.work_view
	await _wait_work(pond_picker)
	_check(pond_picker.selected_job().get("id") == "harvest:P25_8", "Notice prioritizes ready fish")
	_press(pond_picker.plot_choices.get_child(1))
	_check(pond_picker.run.disabled and not pond_picker.run.visible, "No early harvest")
	_press(pond_picker.plot_choices.get_child(2))
	_check(pond_picker.selected_job().get("id") == "plant:P27_8", "Empty pond slot can be stocked")
	_press(pond_picker.run)
	await process_frame
	_check(pond_picker.busy and pond_picker.pending_action.get("id") == "plant:P27_8"
		and not farm.life.walker.route.is_empty(), "Walk before dispatch")
	_press(pond_picker.cancel_walk)
	await process_frame
	_check(host.work_view == null and farm.life.walker.working == 0, "Cancel before reaching pond")
	_press(farm.life.notices[1])
	await process_frame
	pond_picker = host.work_view
	await _wait_work(pond_picker)
	_check(not pond_picker.snapshot.livestock[2].stocked, "Cancelled fish was never stocked")
	_press(pond_picker.close)
	await process_frame
	_press(farm.life.notices[2])
	await process_frame
	var coop_picker = host.work_view
	await _wait_work(coop_picker)
	_check(coop_picker.pending_confirm == "repair:COOP" and coop_picker.detail.visible, "Repair quote before stocking")
	_press(coop_picker.close)
	await process_frame
	var empty: Dictionary = farm.last_crops[2]
	_click(farm.camera.unproject_position(farm.plot_position(empty)))
	await process_frame
	_check(host.work_view != null, "Tapping original empty land opens its own seed selection")
	if host.work_view == null:
		_finish(key, "FARM_BUNDLE")
		return
	var picker = host.work_view
	await _wait_work(picker)
	_check(picker.tile_id == empty.id and picker.plot_jobs.size() > 1 and not picker.group_select.visible,
		"Only jobs for the chosen plot are displayed")
	for option in picker.plot_jobs:
		_check(option.id.begins_with("plant:" + empty.id + ":"), "No actions from other plots")
	var funds: int = picker.snapshot.gold
	if picker.plot_jobs.size() > 1:
		_press(picker.plot_choices.get_child(1))
		_check(picker.selected_job().id == picker.plot_jobs[1].id and not picker.busy,
			"Changing seed does not submit it")
	_press(picker.close)
	await process_frame
	var first: Vector3 = farm.plot_position(farm.last_crops[0])
	var sign: Button = farm.life.notices[4]
	_check(sign.is_visible_in_tree() and sign.size.y >= 44, "Expansion sign is accessible")
	_press(sign)
	await process_frame
	if host.work_view == null:
		_check(false, "Open offer from the field")
		_finish(key, "FARM_BUNDLE")
		return
	await _wait_work(host.work_view)
	var quote = host.work_view
	_check(quote.snapshot.gold == funds and farm.last_crops[2].species == null, "Closing the seed chooser costs nothing")
	_check(quote.pending_confirm == "reclaim:0" and quote.snapshot.reclaimed == 0 and quote.detail.visible,
		"Opening the sign quotes the next plot without charging")
	var balance := int(quote.snapshot.gold)
	_press(quote.close)
	await process_frame
	if not await _open_work(host):
		_finish(key, "FARM_BUNDLE")
		return
	var view = host.work_view
	_check(view.snapshot.gold == balance and view.snapshot.reclaimed == 0, "Cancel keeps the original land and gold")
	var initial_fields := int(view.snapshot.fields)
	var bounds: Rect2 = view.run.get_global_rect()
	_check(bounds.size.y >= 44.0 and root.get_visible_rect().encloses(bounds), "Farm work fits in the window")
	var stone := int(view.snapshot.stone)
	await _job(view, "clear:R_", true, true)
	_check(view.snapshot.stone > stone, "Clearing produces stone")
	for id in ["WELL", "HOUSE", "COOP", "KITCHEN"]:
		await _job(view, "repair:" + id)
	await _job(view, "reclaim:0")
	await _job(view, "reclaim:1")
	_check(view.snapshot.fields > initial_fields and view.snapshot.reclaimed == 2,
		"Ordered reclaim exposes the new land")
	await _capture(key + "-viec-dien-trang.png")

	await _job(view, "plant:P20_13")
	await _job(view, "plant:P27_8")
	await _job(view, "harvest:P25_8")
	await _job(view, "water:P6_7")
	_check(not _select(view, "water:P6_7"), "Watering the same crop is no longer offered")
	await _job(view, "dredge")
	_check(view.snapshot.mud > 0, "Dredging puts mud in the inventory")
	await _job(view, "mud:P6_7")
	_check("HOÀNG KIM" in view.feedback.text, "The deterministic test draw produces Golden Rice")
	await _job(view, "harvest:P6_7")
	_check(_stock(view, "CROP_01") > 2, "Golden harvest adds the engine-scaled rice yield")
	await _job(view, "plant:P6_7:CROP_01")
	await _job(view, "plant:P7_7:CROP_04")
	await _job(view, "plant:P8_7:CROP_05")
	await _job(view, "plant:P5_8:CROP_02")
	await _job(view, "plant:P6_8:CROP_03")
	await _job(view, "water-all")
	_press(view.close)
	await process_frame
	if not await _enter(host, 0):
		_finish(key, "FARM_BUNDLE")
		return
	deadline = Time.get_ticks_msec() + 5500
	while farm.last_crops.size() < 28 and Time.get_ticks_msec() < deadline:
		await process_frame
	_check(farm.last_crops.size() == 28 and farm.life.offer.is_empty(), "Both new regions are on the map")
	_check(first == farm.plot_position(farm.last_crops[0]), "Original plot stays fixed")
	_check(farm.plot_nodes.size() == 28 and farm.beds.get_child_count() == 28, "One live group per plot")
	var outer: Dictionary = farm.last_crops.back()
	var at: Vector2 = farm.camera.unproject_position(farm.plot_position(outer))
	_check(root.get_visible_rect().has_point(at), "Outer plot remains in the playable viewport")
	_check(host.work_view == null, "No pending purchase after opening Garden")
	var young = host.room_view
	_press(young.switch_beds)
	await process_frame
	_check(young.page == 1 and young.plots.size() == 4, "Seeded plots appear in the garden")
	for slot in 2:
		_check(young.harvest_buttons[slot].disabled and young.art.beds[slot].visible
			and young.art.beds[slot].get_child(0).scale.x < 1.0, "Young plants cannot be collected")
	await _capture(key + "-luong-non.png")
	if not await _return(host) or not await _open_work(host):
		_finish(key, "FARM_BUNDLE")
		return
	view = host.work_view
	var gold := int(view.snapshot.gold)
	await _job(view, "sell:CROP_01")
	_check(view.snapshot.gold > gold, "HTX sale credits gold")
	await _job(view, "skip:0:", true, true)
	await _job(view, "refresh", false)
	var refreshed := false
	for index in 18:
		if not _select(view, "clock"):
			break
		await _perform(view)
		if _select(view, "refresh") and await _perform(view):
			refreshed = true
			break
	_check(refreshed and _select(view, "skip:0:", true), "HTX issues a replacement after cooldown")
	_press(view.close)
	await process_frame
	if not await _enter(host, 0):
		_finish(key, "FARM_BUNDLE")
		return
	var garden = host.room_view
	_press(garden.switch_beds)
	await process_frame
	_check(garden.page == 1 and garden.plots.size() == 4, "Garden opens all four planted vegetables")
	if garden.plots.size() != 4:
		_finish(key, "FARM_BUNDLE")
		return
	var models := {"P8_7":"mustard_greens", "P6_8":"waxy_corn", "P7_7":"CROP_04", "P5_8":"CROP_02"}
	for page in 2:
		for slot in 2:
			var row: Dictionary = garden.plots[page*2 + slot]
			var model: String = models[row.id]
			var bed: Node3D = garden.art.beds[slot]
			_check(bed.visible and bed.get_child_count() == 9, "Full patch for " + row.id)
			if model.begins_with("CROP"):
				var sprout: MeshInstance3D = bed.get_child(0)
				_check(row.species == model and sprout.mesh == bed.get_child(8).mesh and sprout.mesh.get_surface_count() == 1,
					"Shared leaf mesh for " + row.id)
				_check(farm.plot_nodes[row.id].get_child(1).mesh == farm.leaves.meshes[model], "Map matches " + row.id)
			else:
				_check(bed.get_child(0).scene_file_path == "res://art/" + model + ".glb", "Correct GLB for " + row.id)
		for step in 18:
			if garden.clock_button.disabled:
				break
			_press(garden.clock_button)
			await _settle(garden)
		_check(garden.plots[page*2].mature and garden.plots[page*2+1].mature, "Pair matures through the shared clock")
		await _capture(key + "-luong-chin-%d.png" % page)
		for slot in 2:
			_press(garden.harvest_buttons[slot])
			await _settle(garden)
			_check(not garden.art.beds[slot].visible and garden.harvest_buttons[slot].disabled, "Cleared only the harvested bed")
			if slot == 0:
				_check(garden.art.beds[1].visible, "Second bed stays in place")
				await _capture(key + "-luong-thu-%d.png" % page)
		_press(garden.switch_beds)
		await process_frame
	_check(garden.page == 0 and garden.art.gold_stalks[0].visible, "Switching back restores rice")
	if not await _return(host) or not await _open_work(host):
		_finish(key, "FARM_BUNDLE")
		return
	view = host.work_view
	_check(_stock(view, "CROP_04") > 0 and _stock(view, "CROP_05") >= 2 and _stock(view, "AQUA_01") > 0,
		"Vegetable and fish ingredients were harvested from the same farm")

	var pot_exists := _select(view, "pot")
	_check(pot_exists, "Pot allows selecting actual ingredients")
	if not pot_exists:
		_finish(key, "FARM_BUNDLE")
		return
	var ingredients := ["AQUA_01", "CROP_05", "CROP_05", "CROP_04"]
	for index in ingredients.size():
		var choice: OptionButton = view.choices[index]
		for option in choice.item_count:
			if choice.get_item_metadata(option) == ingredients[index]:
				choice.select(option)
				break
	var before: Array = view.snapshot.ingredients.duplicate(true)
	var gems := int(view.snapshot.gems)
	var discovered := await _perform(view)
	_check(discovered and view.snapshot.potKnown and view.snapshot.ingredients == before
		and view.snapshot.gems > gems, "Discovery earns its reward and preserves ingredients · " + view.feedback.text)
	await _capture(key + "-viec-noi-dat.png")
	await _job(view, "talk:BAC_BAY")
	var points := int(view.snapshot.npcPoints.BAC_BAY)
	await _job(view, "talk:BAC_BAY")
	_check(points > 0 and view.snapshot.npcPoints.BAC_BAY == points, "Talking twice only gives points once a day")
	var gift_stock := _stock(view, "CROP_01")
	await _job(view, "gift:BAC_BAY:CROP_01")
	await _job(view, "gift:BAC_BAY:CROP_01", false)
	_check(_stock(view, "CROP_01") == gift_stock - 1 and view.snapshot.npcPoints.BAC_BAY > points,
		"NPC gift consumes one item and a repeat changes nothing")
	await _job(view, "chapter:1", false)
	await _job(view, "path:EMP")
	await _job(view, "chapter:1")
	var claimed: Array = view.snapshot.claimed
	_check(claimed.any(func(number: Variant) -> bool: return int(number) == 1) and not _select(view, "chapter:1"),
		"Chapter 1 is claimed once")
	_press(view.close)
	await process_frame
	if not await _open_inventory(host):
		_finish(key, "FARM_BUNDLE")
		return
	var stock: Dictionary = host.inventory_view.snapshot
	for crop in ["greens", "corn", "onion", "mustard"]:
		_check(stock[crop] > 0 and host.inventory_view.values[crop].text == str(stock[crop]), "Harvest displayed for " + crop)
	await _capture(key + "-kho-rau.png")
	await _close_inventory(host)
	if not await _open_work(host):
		_finish(key, "FARM_BUNDLE")
		return
	view = host.work_view
	await _job(view, "soup")
	_press(view.close)
	await process_frame
	_check(host.work_view == null, "Closing work restores map")
	if not await _enter(host, 4):
		_finish(key, "FARM_BUNDLE")
		return
	var kitchen = host.room_view
	_check("Canh Cải" in kitchen.dish_title.text and kitchen.snapshot.state == "cooking", "Bếp restores the soup started in the work board")
	_check(kitchen.art.steam.visible and not kitchen.art.bowl.visible and not kitchen.art.soup.visible
		and kitchen.collect_button.text == "Nhận canh" and "Canh trong Kho" in kitchen.stock.text,
		"Soup uses its own controls and stock, with an empty tray while cooking")
	_press(kitchen.clock_button)
	await _settle(kitchen)
	_check(kitchen.art.soup.visible and not kitchen.art.bowl.visible and not kitchen.art.steam.visible
		and kitchen.art.soup.scene_file_path == "res://art/fish_soup_bowl.glb" and "nhận canh" in kitchen.stage.text,
		"Ready soup shows only the imported soup bowl")
	await _capture(key + "-bep-canh.png")
	_press(kitchen.collect_button)
	await _settle(kitchen)
	_check(kitchen.snapshot.soup == 1 and not kitchen.art.soup.visible and not kitchen.art.bowl.visible,
		"Soup goes to the shared inventory and clears the tray")
	_check("Canh Cải" in kitchen.feedback.text and "🍽" not in kitchen.feedback.text, "Readable receipt for soup")
	if not await _return(host) or not await _open_inventory(host):
		_finish(key, "FARM_BUNDLE")
		return
	_check(host.inventory_view.snapshot.soup == 1 and host.inventory_view.values.soup.text == "1", "Inventory displays the soup")
	for crop in ["greens", "corn", "onion", "mustard", "fish"]:
		var cost := int({"onion": 1, "mustard": 2, "fish": 1}.get(crop, 0))
		_check(host.inventory_view.values[crop].text == str(stock[crop] - cost), "Soup balance for " + crop)
	await _capture(key + "-viec-kho-canh.png")
	# Exercise the visual cache on a detached snapshot, never the dispatcher.
	var sample := {"gold":0, "stamina":0, "expansion":null, "riceSlots":[], "pond":[], "coop":[],
		"kitchen":{"state":"idle","isSoup":false}, "plots":farm.last_crops.duplicate(true)}
	var keep: Node3D = farm.plot_nodes[sample.plots[1].id]
	var changed: Node3D = farm.plot_nodes[sample.plots[0].id]
	sample.plots[0].mature = not sample.plots[0].mature
	farm.sync_land(sample)
	_check(farm.plot_nodes[sample.plots[1].id] == keep and not changed.is_inside_tree(),
		"Updating one plot preserves its neighbor and detaches stale geometry")
	var removed: Dictionary = sample.plots.pop_back()
	farm.sync_land(sample)
	_check(not farm.plot_nodes.has(removed.id) and farm.beds.get_child_count() == sample.plots.size(),
		"Smaller snapshots remove old plots even when the array is reused")
	_finish(key, "FARM_BUNDLE")
