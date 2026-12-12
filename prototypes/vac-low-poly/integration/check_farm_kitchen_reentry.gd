extends "./check_farm_inventory.gd"

# Exercise the connected controls without relying on headless viewport coordinates.
func _press(button: Button) -> void:
	_check(button.is_visible_in_tree() and not button.disabled, "Control available: " + button.text)
	if button.is_visible_in_tree() and not button.disabled:
		button.pressed.emit()

func _run() -> void:
	var host = INTEGRATION.instantiate()
	root.add_child(host)
	await process_frame
	await _exercise(host)
	_finish("button signals + loopback", "FARM_KITCHEN_REENTRY")

func _exercise(host: Node) -> void:
	if not await _enter(host, 0):
		return
	var garden = host.room_view
	var growing: Node3D = garden.art.green_stalks[1]
	var ripe: Node3D = garden.art.gold_stalks[0]
	_check(growing.scene_file_path == "res://asset/lua-dang-lon.glb"
		and ripe.scene_file_path == "res://asset/lua-chin.glb"
		and growing.visible and ripe.visible and not garden.art.green_stalks[0].visible
		and not garden.art.gold_stalks[1].visible, "Each plot shows the matching imported rice model")
	var initial_rice := int(garden.current.after)
	_press(garden.harvest_buttons[1])
	await _settle(garden)
	_check(garden.current.results == [false] and garden.current.after == initial_rice
		and growing.visible and not garden.art.gold_stalks[1].visible,
		"Early harvest leaves the growing model and stock intact")
	await _harvest(garden, 0)
	_check(not ripe.visible and not garden.art.green_stalks[0].visible and growing.visible,
		"Harvest clears only the selected plot")
	_press(garden.clock_button)
	await _settle(garden)
	_check(not growing.visible and garden.art.gold_stalks[1].visible, "Growth deadline swaps to the ripe model")
	await _harvest(garden, 1)
	_check(not garden.art.green_stalks[1].visible and not garden.art.gold_stalks[1].visible
		and garden.current.after == 4, "Both harvested plots are bare and the garden supplies four rice")
	if not await _return(host) or not await _enter(host, 4):
		return
	var kitchen = host.room_view
	var pot: Node3D = kitchen.art.get_node_or_null("NoiDat")
	var rice_bowl: Node3D = kitchen.art.bowl
	_check(pot != null and pot.scene_file_path == "res://asset/noi-dat.glb" and pot.get_child_count() > 0,
		"Kitchen mounts the imported clay pot")
	_check(rice_bowl.scene_file_path == "res://asset/bat-com.glb" and rice_bowl.get_child_count() > 0
		and not rice_bowl.visible, "Idle kitchen keeps the imported rice bowl hidden")
	_check(kitchen.snapshot.riceCost == 3, "Recipe costs three rice")
	_press(kitchen.cook_button)
	await _settle(kitchen)
	_check(kitchen.snapshot.state == "cooking" and kitchen.snapshot.rice == 1, "One recipe paid")
	var pending: Dictionary = kitchen.snapshot.duplicate(true)
	if not await _return(host):
		return
	var port := OS.get_environment("VAC_P2_EGGS_PORT")
	OS.set_environment("VAC_P2_EGGS_PORT", "1")
	_press(host.farm_view.tabs[4])
	await _opened(host)
	OS.set_environment("VAC_P2_EGGS_PORT", port)
	kitchen = host.room_view
	_check(kitchen != null and host.room_index == 4, "Re-enters the kitchen during the read fault")
	if kitchen == null or host.room_index != 4:
		return
	_check(not kitchen.busy and not kitchen.board_open and kitchen.snapshot.is_empty()
		and kitchen.stock.text.is_empty() and kitchen.stage.text.is_empty()
		and kitchen.feedback.text == "Chưa đọc được bếp." and kitchen.reload_button.visible
		and not kitchen.cook_button.visible and not kitchen.collect_button.visible,
		"Failed read displays retry and clears unverified stock and job labels")
	_check(not kitchen.art.steam.visible and not kitchen.art.fire.visible and not kitchen.art.bowl.visible
		and not kitchen.art.soup.visible and not kitchen.art.is_processing(), "Failed read has no stale dish or fire")
	_press(kitchen.reload_button)
	_check(kitchen.busy, "Retry starts a new native request")
	await _settle(kitchen)
	_check(kitchen.board_open and kitchen.snapshot.get("state") == "cooking"
		and kitchen.snapshot.get("readyAt") == pending.readyAt and kitchen.snapshot.get("at") == pending.at
		and kitchen.snapshot.get("rice") == pending.rice and kitchen.snapshot.get("cookedRice") == pending.cookedRice,
		"Retry restores the same running batch, deadline, clock and shared stock")
	_check(kitchen.art.steam.visible and not kitchen.art.bowl.visible and kitchen.clock_button.visible
		and kitchen.collect_button.visible and not kitchen.reload_button.visible and not kitchen.cook_button.visible
		and kitchen.feedback.text.is_empty(), "Retry restores cooking controls and steam")
	if not kitchen.board_open:
		return
	_press(kitchen.clock_button)
	await _settle(kitchen)
	_check(kitchen.snapshot.state == "ready" and kitchen.art.bowl.visible and not kitchen.art.steam.visible,
		"Ready batch shows the imported rice bowl and hides steam")
	_press(kitchen.collect_button)
	await _settle(kitchen)
	_check(kitchen.snapshot.ok and kitchen.snapshot.state == "idle"
		and kitchen.snapshot.cookedRice == 1 and kitchen.snapshot.rice == 1 and not kitchen.art.bowl.visible,
		"One meal collected and the rice bowl is hidden again")

	if not await _return(host) or not await _enter(host, 4):
		return
	kitchen = host.room_view
	_check(kitchen.snapshot.state == "idle" and kitchen.snapshot.readyAt == null
		and kitchen.snapshot.cookedRice == 1 and kitchen.snapshot.rice == 1
		and not kitchen.collect_button.visible and kitchen.cook_button.visible
		and kitchen.feedback.text.is_empty(), "Reopened kitchen restores idle controls and clears receipt")

	# Deliberately replay the connected collect signal after completion, bypassing visibility.
	# This submits a fresh POST through the normal native HTTPRequest handler.
	kitchen.collect_button.pressed.emit()
	_check(kitchen.busy, "Settled duplicate starts a new request")
	await _settle(kitchen)
	_check(kitchen.snapshot.get("ok") == false and kitchen.snapshot.state == "idle"
		and kitchen.snapshot.readyAt == null and kitchen.snapshot.rice == 1
		and kitchen.snapshot.cookedRice == 1 and not kitchen.feedback.text.is_empty(),
		"Dispatcher rejects the duplicate and preserves both balances")

	if not await _return(host) or not await _open_inventory(host):
		return
	var view = host.inventory_view
	var first: Dictionary = view.snapshot.duplicate(true)
	_check(first.get("rice") == 1 and first.get("cookedRice") == 1, "Inventory receives final kitchen balances")
	await _close_inventory(host)
	if not await _open_inventory(host):
		return
	view = host.inventory_view
	_check(view.snapshot == first and view.values.rice.text == "1" and view.values.cookedRice.text == "1"
		and view.status.text.is_empty(), "Reopened inventory labels show one rice and one meal")
