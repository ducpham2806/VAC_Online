extends SceneTree

const Farm := preload("res://farm.tscn")
const SCREEN_MARGIN := 12.0

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	var farm = Farm.instantiate()
	root.add_child(farm)
	await process_frame
	await process_frame
	var window := root.get_visible_rect()
	var errors: PackedStringArray = []
	if not farm.camera.projection == Camera3D.PROJECTION_ORTHOGONAL:
		errors.append("Camera must stay orthographic")
	var half_side: float = farm.MAP_SIDE * 0.5
	for x in [-half_side, half_side]:
		for z in [-half_side, half_side]:
			for y in [-1.02, 0.14]:
				var point: Vector2 = farm.camera.unproject_position(Vector3(x, y, z))
				if not window.grow(-SCREEN_MARGIN).has_point(point) or point.y > window.end.y - 71.0:
					errors.append("Square map viewport cut at " + str(point))
	for index in [1, 2, 3, 4, 0]:
		var button: Button = farm.tabs[index]
		var bounds := button.get_global_rect()
		if bounds.size.y < 44.0 or not window.encloses(bounds):
			errors.append("Invalid hit target for " + button.text)
		var down := InputEventMouseButton.new()
		down.position = bounds.get_center()
		down.global_position = down.position
		down.button_index = MOUSE_BUTTON_LEFT
		down.pressed = true
		root.push_input(down)
		var up := down.duplicate() as InputEventMouseButton
		up.pressed = false
		root.push_input(up)
		await process_frame
		if not button.button_pressed or farm.region_label.text != farm.DESCRIPTIONS[index]:
			errors.append("HUD input failed for " + button.text)
		if not farm.marker.position.is_equal_approx(farm.REGIONS[index] + Vector3.UP * 0.32):
			errors.append("Selection marker failed for " + button.text)
		if DisplayServer.get_name() != "headless":
			RenderingServer.force_draw(false)
			var image := root.get_texture().get_image()
			var file := "%s/%dx%d-%d.png" % [OS.get_environment("VAC_ART_SHOTS"), window.size.x, window.size.y, index]
			if image == null or image.get_size() != Vector2i(window.size) or image.save_png(file) != OK:
				errors.append("Failed to save " + file)
	for error in errors:
		push_error(error)
	print("VAC low-poly %dx%d: %s" % [window.size.x, window.size.y, "PASS" if errors.is_empty() else "FAIL"])
	quit(0 if errors.is_empty() else 1)
