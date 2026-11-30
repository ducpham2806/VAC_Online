extends SceneTree
const SCENE := preload("res://Live.tscn")
const LOW_POLY := preload("res://LowPoly.tscn")

var failures := 0
var checks := 0

func _initialize() -> void:
	call_deferred("_run")

func _check(ok: bool, detail: String) -> void:
	checks += 1
	if not ok:
		failures += 1
		push_error(detail)

func _press(button: Button) -> void:
	var position := root.get_final_transform() * button.get_global_rect().get_center()
	for down in [true, false]:
		var event := InputEventMouseButton.new()
		event.button_index = MOUSE_BUTTON_LEFT
		event.position = position
		event.global_position = position
		event.pressed = down
		Input.parse_input_event(event)
		Input.flush_buffered_events()

func _settle(scene: Node) -> void:
	var deadline := Time.get_ticks_msec() + 6000
	while scene.busy and Time.get_ticks_msec() < deadline:
		await process_frame
	_check(not scene.busy, "Yêu cầu cục bộ hoàn tất")

func _capture(dir: String, filename: String) -> void:
	if dir.is_empty():
		return
	await process_frame
	RenderingServer.force_draw(false)
	var image := root.get_texture().get_image()
	var window_size := root.size
	var content := image.get_size()
	var valid := content.x <= window_size.x and content.y <= window_size.y
	_check(valid and (content.x == window_size.x or content.y == window_size.y),
		"Viewport giữ tỷ lệ trong cửa sổ: " + filename)
	if valid:
		# Godot exposes only the viewport texture, without its window margins.
		var frame := Image.create_empty(window_size.x, window_size.y, false, image.get_format())
		frame.fill(Color(0.13, 0.105, 0.078))
		frame.blit_rect(image, Rect2i(Vector2i.ZERO, content), (window_size - content) / 2)
		_check(frame.save_png(dir.path_join(filename)) == OK, "Lưu ảnh: " + filename)

func _run() -> void:
	var shots := OS.get_environment("VAC_P2_EGGS_SHOTS")
	var low_poly := "--low-poly" in OS.get_cmdline_user_args()
	var scene = (LOW_POLY if low_poly else SCENE).instantiate()
	root.add_child(scene)
	await _settle(scene)
	if not scene.board_open:
		_check(false, "Không mở được chuồng cục bộ")
		quit(1)
		return

	var size_key := "%dx%d" % [root.size.x, root.size.y]
	for button: Button in [scene.board_button, scene.clock_button, scene.harvest_buttons[0], scene.harvest_buttons[1]]:
		var height := (root.get_final_transform() * button.size - root.get_final_transform().origin).y
		_check(height >= (44.0 if low_poly else 38.0), "Vùng chạm đủ chiều cao: " + button.text)
	if low_poly:
		_check(scene.art.camera.projection == Camera3D.PROJECTION_ORTHOGONAL and scene.art.CAMERA_OFFSET.x > 0.0,
			"Góc trực giao hơi chéo")
		_check(scene.art.hens[0].visible and scene.art.hens[1].visible and scene.art.eggs[0].visible and not scene.art.eggs[1].visible,
			"Hai gà hiện, trứng chỉ hiện trong tổ đủ lứa")
		var viewport := root.get_visible_rect()
		_check(viewport.encloses(scene.status.get_global_rect()) and viewport.encloses(scene.motion_button.get_global_rect()),
			"Hàng trạng thái và nút giảm chuyển động nằm trong cửa sổ")
		_check(not scene.harvest_buttons[0].get_global_rect().intersects(scene.harvest_buttons[1].get_global_rect()),
			"Hai nút thu tách biệt")
	var initial: Array = scene.current.board.duplicate(true)
	var stock := int(scene.current.after)
	_check(initial[0].mature and not initial[1].mature, "Dữ liệu mẫu có một ô chưa đủ lứa")
	_check(scene.count == 0 and scene.active.is_empty(), "Mở chuồng yên lặng")

	_press(scene.harvest_buttons[1])
	_check(scene.busy, "Bấm nút thu sớm có gửi tới engine")
	await _settle(scene)
	_check(scene.current.results == [false] and "Chưa thu" in scene.status.text, "Engine từ chối thu sớm")
	_check(scene.count == 0 and scene.active.is_empty(), "Thu sớm không phát +1")
	_check(scene.current.board == initial and scene.current.after == stock, "Thu sớm giữ lịch và kho")
	await _capture(shots, size_key + "-thu-som.png")

	_press(scene.clock_button)
	await _settle(scene)
	_check(scene.current.board[0].mature and scene.current.board[1].mature,
		"Tới mốc thử: cả hai ô đủ lứa")
	var beside: Dictionary = scene.current.board[1].duplicate(true)

	_press(scene.harvest_buttons[0])
	_check(scene.busy, "Bấm nút thu ô 1 gửi tới engine")
	_press(scene.harvest_buttons[0])
	await _settle(scene)
	_check(scene.count == 1 and scene.frame(0) >= 0 and scene.frame(1) == -1, "+1 chỉ hiện ở ô 1 đúng một lần")
	_check(scene.current.after == stock + 1 and scene.current.board[1] == beside, "Kho +1 và ô 2 vẫn đủ lứa")
	_check(scene.current.board[0].matureAt > scene.current.at and scene.current.board[0].cycles == initial[0].cycles - 1,
		"Ô 1 có lịch kế và giảm đúng một lứa")
	if low_poly:
		_check(not scene.art.eggs[0].visible and scene.art.eggs[1].visible,
			"Sau lượt thu, tổ ô 1 hết trứng còn ô 2 vẫn có trứng")
		_check(scene.cue_center(0).distance_to(scene.art.project_slot(0, Vector3(0.72, 1.12, 0.30))) < 26.0
			and scene.cue_center(0).distance_to(scene.cue_center(1)) > 80.0, "Dấu ô 1 neo vào đúng tổ trong cảnh")
	await _capture(shots, size_key + "-thu-o-1.png")

	_press(scene.harvest_buttons[0])
	await _settle(scene)
	_check(scene.current.results == [false] and scene.count == 1 and scene.active.is_empty() and scene.current.after == stock + 1,
		"Thu lại trước lứa mới bị từ chối, kho không tăng")
	var first_state: Array = scene.current.board.duplicate(true)

	_press(scene.board_button)
	_check(not scene.board_open and scene.active.is_empty(), "Đóng chuồng gỡ dấu")
	_press(scene.board_button)
	_check(scene.busy, "Mở lại đọc trạng thái từ engine")
	await _settle(scene)
	_check(scene.board_open and scene.current.after == stock + 1 and scene.current.board == first_state,
		"Mở lại giữ kho và lịch lứa hai ô")
	_check(scene.count == 1 and scene.active.is_empty() and "Lứa kế" in scene.schedules[0].text,
		"Mở lại hiện lịch kế và không phát lại +1")
	if low_poly:
		_check(not scene.art.eggs[0].visible and scene.art.eggs[1].visible and scene.states[0].visible,
			"Mở lại phản ánh đúng cả hai tổ")
		_press(scene.motion_button)
		_check(scene.reduced, "Bật giảm chuyển động qua nút thật")
	await _capture(shots, size_key + "-mo-lai.png")

	_press(scene.harvest_buttons[1])
	await _settle(scene)
	_check(scene.count == 2 and scene.frame(0) == -1 and scene.frame(1) >= 0, "Thu ô 2 chỉ hiện +1 tại ô 2")
	_check(scene.current.after == stock + 2 and scene.current.board[0] == first_state[0],
		"Thu ô 2 cộng thêm đúng một trứng và giữ lịch ô 1")
	_check(scene.current.board[1].matureAt > scene.current.at and scene.current.board[1].cycles == beside.cycles - 1,
		"Ô 2 có lịch kế và giảm đúng một lứa")
	if low_poly:
		_check(not scene.art.eggs[0].visible and not scene.art.eggs[1].visible, "Cả hai tổ hết trứng sau hai lượt")
		_check(scene.cue_center(1).is_equal_approx(scene.art.project_slot(1, Vector3(0.72, 1.12, 0.30))),
			"Dấu ô 2 ở đúng tổ và đứng yên khi giảm chuyển động")
	await _capture(shots, size_key + "-thu-o-2.png")
	await create_timer(0.80).timeout
	_check(scene.count == 2 and scene.active.is_empty(), "Hiệu ứng tự tắt sau biên nhận")

	print("EGGS_LIVE %s %s: %d/%d" % ["LOW_POLY" if low_poly else "PIXEL", size_key, checks - failures, checks])
	quit(0 if failures == 0 else 1)
