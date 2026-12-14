extends SceneTree

const INTEGRATION := preload("./IntegratedFarm.tscn")
var checks := 0
var failures := 0

func _initialize() -> void:
	_run.call_deferred()

func _check(ok: bool, detail: String) -> void:
	checks += 1
	if not ok:
		failures += 1
		push_error(detail)

func _click(at: Vector2) -> void:
	var position := root.get_final_transform() * at
	for pressed in [true, false]:
		var event := InputEventMouseButton.new()
		event.button_index = MOUSE_BUTTON_LEFT
		event.position = position
		event.global_position = position
		event.pressed = pressed
		Input.parse_input_event(event)
		Input.flush_buffered_events()

func _press(button: Button) -> void:
	_click(button.get_global_rect().get_center())

func _opened(host: Node) -> bool:
	await process_frame
	var deadline := Time.get_ticks_msec() + 5500
	while host.room_view != null and host.room_view.busy and Time.get_ticks_msec() < deadline:
		await process_frame
	return host.room_view != null and host.room_view.board_open and not host.room_view.busy

func _settle(coop: Node) -> void:
	var deadline := Time.get_ticks_msec() + 5500
	while coop.busy and Time.get_ticks_msec() < deadline:
		await process_frame
	_check(not coop.busy, "Dispatcher response completed")

func _capture(filename: String) -> void:
	var shots := OS.get_environment("VAC_P2_EGGS_SHOTS")
	if shots.is_empty() or DisplayServer.get_name() == "headless":
		return
	await process_frame
	RenderingServer.force_draw(false)
	var image := root.get_texture().get_image()
	_check(image != null and image.get_size() == root.size and image.save_png(shots.path_join(filename)) == OK,
		"Full window capture " + filename)

func _run() -> void:
	var host = INTEGRATION.instantiate()
	root.add_child(host)
	await process_frame
	var key := "%dx%d" % [root.size.x, root.size.y]
	var farm = host.farm_view
	var actor = farm.life.walker
	var greeted := false
	var grounded := true
	for sample in 180:
		actor.pose(sample / 12.0)
		greeted = greeted or actor.arms[1].rotation.z > 1.5
		var sole := minf(actor.feet[0].global_position.y, actor.feet[1].global_position.y)
		grounded = grounded and absf(sole - .232) < .006
	_check(grounded and greeted, "Foot contact and greeting across a complete walk")
	actor.pose(farm.life.elapsed)
	farm.life.reduced = true
	var paused: Transform3D = actor.transform
	await process_frame
	_check(actor.transform == paused, "Reduced motion holds the farmer in place")
	farm.life.reduced = false
	actor.go(Vector3(3, .145, .43), 0, true)
	var dry := true
	var arrived := false
	for tick in 420:
		actor.advance(tick / 60.0, 1.0 / 60)
		dry = dry and not farm.POND_HITBOX.has_point(actor.position)
		arrived = arrived or (actor.position.is_equal_approx(Vector3(3, .145, .43)) and actor.working > 0)
	_check(dry and arrived and is_zero_approx(actor.position.x) and actor.working == 0,
		"Farmer reaches bank, works and stays out of water")
	_check(farm != null and host.room_view == null and root.content_scale_size == Vector2i.ZERO,
		"Launcher opens the farm")
	if farm == null:
		_finish(key)
		return
	_check(farm.camera.projection == Camera3D.PROJECTION_ORTHOGONAL and farm.camera.position.x > 0.0,
		"Farm uses the angled orthographic camera")
	for point in farm.REGIONS + [Vector3(4.76,0.16,3.95), Vector3(-5.48,0.16,3.98)]:
		var front: Vector2 = farm.camera.unproject_position(point)
		_check(front.y < farm.tabs[0].get_global_rect().position.y and root.get_visible_rect().has_point(front), "Every farm target clears the tabs")
	await _capture(key + "-map-vuong.png")
	_click(farm.camera.unproject_position(Vector3(0.0, 0.15, 1.3)))
	await process_frame
	_check(host.farm_view == farm and host.room_view == null, "Clicking the farm path leaves the overview open")
	_press(farm.tabs[2])
	var opened := await _opened(host)
	_check(opened and host.farm_view == farm and farm.is_visible_in_tree() and farm.camera.current, "Coop tab opens the existing 2-slot board")
	if not opened:
		_finish(key)
		return

	var coop = host.room_view
	for bird in coop.art.hens:
		_check(bird.scene_file_path == "res://art/ga_ri_hen.glb", "Each pen uses the imported Gà Ri")
	await process_frame
	_check(coop.art.hens[0].visible and coop.art.hens[1].visible, "Both stocked pens display Gà Ri")
	await _capture(key + "-ga-ri.png")
	var back: Button = coop.farm_return_button
	var hit_height := (root.get_final_transform() * back.size - root.get_final_transform().origin).y
	_check(hit_height >= 44.0 and root.get_visible_rect().encloses(back.get_global_rect()), "Return control fits with a 44px target")
	var initial: Array = coop.current.board.duplicate(true)
	var stock := int(coop.current.after)
	_press(coop.harvest_buttons[1])
	await _settle(coop)
	_check(coop.current.results == [false] and coop.active.is_empty() and coop.current.after == stock and coop.current.board == initial,
		"Early harvest has no cue and changes no stock or schedule")
	_press(coop.clock_button)
	await _settle(coop)
	var aside: Dictionary = coop.current.board[1].duplicate(true)
	_press(coop.harvest_buttons[0])
	_check(coop.busy and back.disabled, "Return is locked while the harvest is in flight")
	_press(coop.harvest_buttons[0])
	await _settle(coop)
	_check(coop.count == 1 and coop.frame(0) >= 0 and coop.frame(1) == -1 and coop.current.after == stock + 1,
		"Rapid repeated input shows one cue on slot 1 and adds one egg")
	_check(coop.current.board[1] == aside and coop.current.board[0].matureAt > coop.current.at,
		"Slot 2 stays ready and slot 1 advances to the next engine deadline")
	_check(coop.art.hens[0].visible and not coop.art.eggs[0].visible and coop.art.eggs[1].visible,
		"Picking eggs keeps the hen and only clears the correct nest")
	await _capture(key + "-chuong-thu.png")

	var first: Array = coop.current.board.duplicate(true)
	_press(back)
	await process_frame
	farm = host.farm_view
	_check(farm != null and host.room_view == null and root.content_scale_size == Vector2i.ZERO,
		"Return restores the square map and its window sizing")
	if farm == null:
		_finish(key)
		return
	_check(farm.tabs[2].button_pressed and farm.region_label.text == "Chuồng Gà Ri", "Return highlights the coop")
	_click(farm.camera.unproject_position(farm.hens[0].position + Vector3.UP * .32))
	await process_frame
	var animal = host.work_view
	_check(animal != null and animal.tile_id == "P20_13", "Tap a moving hen")
	if animal == null:
		_finish(key, "FARM_COOP")
		return
	var deadline := Time.get_ticks_msec() + 5500
	while animal.busy and Time.get_ticks_msec() < deadline:
		await process_frame
	_press(animal.close)
	await process_frame
	_click(farm.camera.unproject_position(farm.COOP_ORIGIN + Vector3(0, 0.77, 0)))
	opened = await _opened(host)
	_check(opened, "The coop building on the map opens the board")
	if not opened:
		_finish(key)
		return
	coop = host.room_view
	_check(coop.current.after == stock + 1 and coop.current.board == first and coop.active.is_empty(),
		"Re-entry preserves stock and both schedules without replaying the cue")
	await _capture(key + "-chuong-mo-lai.png")
	_press(coop.harvest_buttons[1])
	await _settle(coop)
	_check(coop.current.after == stock + 2 and coop.frame(1) >= 0 and coop.frame(0) == -1 and coop.current.board[0] == first[0],
		"Slot 2 still adds one and preserves slot 1's schedule")
	# Change selection without first pressing Close. The camera and farm nodes must survive.
	var original_camera: Camera3D = farm.camera
	for slot in [0, 1, 3, 4, 2]:
		var at: Vector2 = original_camera.unproject_position(farm.REGIONS[slot] + Vector3.UP * 0.22)
		_check(not host.tools.get_global_rect().has_point(at), "Board leaves the next location exposed")
		_click(at)
		var selected := await _opened(host)
		_check(selected and host.room_index == slot and host.farm_view == farm and original_camera.current,
			"Tap another building on the same land " + str(slot))
	_finish(key)

func _finish(key: String, suite := "FARM_COOP") -> void:
	print("%s %s: %d/%d" % [suite, key, checks - failures, checks])
	quit(0 if failures == 0 else 1)
