extends SceneTree
const SCENE := preload("res://Live.tscn")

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
	var screenshot_dir := OS.get_environment("VAC_P2_HTX_SHOTS")
	var scene = SCENE.instantiate()
	root.add_child(scene)
	await _settle(scene)
	if not scene.board_open:
		_check(false, "Không mở được bảng từ máy chủ cục bộ")
		quit(1)
		return

	var size_key := "%dx%d" % [root.size.x, root.size.y]
	for button: Button in [scene.board_button, scene.delivery_buttons[0], scene.delivery_buttons[1], scene.delivery_buttons[2]]:
		var window_height := (root.get_final_transform() * button.size - root.get_final_transform().origin).y
		_check(window_height >= 38.0, "Nút đủ chỗ chạm: " + button.text)
	var initial: Array = scene.current.board.duplicate(true)
	var initial_gold: int = scene.wallet
	var initial_stock: int = scene.rice_stock
	_check(initial[0].id == 1 and initial[1].id == 2 and initial_stock == initial[0].qty,
		"Trạng thái ban đầu đọc từ dispatcher")
	_check(scene.starts == 0 and scene.frame() == -1, "Mở bảng không phát dấu")

	_press(scene.delivery_buttons[1])
	_check(scene.busy, "Bấm Giao phiếu ô thiếu hàng thật sự gửi yêu cầu")
	await _settle(scene)
	_check("thiếu" in scene.caption.text.to_lower(), "Engine từ chối phiếu thiếu hàng")
	_check(scene.starts == 0 and scene.frame() == -1 and not "Đã giao" in scene.receipt_line.text,
		"Phiếu bị từ chối không hiện dấu")
	_check(scene.current.board == initial and scene.wallet == initial_gold and scene.rice_stock == initial_stock,
		"Phiếu bị từ chối giữ bảng, kho và vàng")
	await _capture(screenshot_dir, size_key + "-tu-choi.png")

	_press(scene.delivery_buttons[0])
	_check(scene.busy, "Bấm Giao phiếu ô đủ hàng thật sự gửi yêu cầu")
	_press(scene.delivery_buttons[0])
	await _settle(scene)
	_check(scene.starts == 1 and scene.frame() >= 0 and scene.stamped_id == 1,
		"Bấm nhanh hai lần chỉ phát dấu của phiếu #1 đúng một lần")
	_check(scene.receipt_line.text == "Đã giao phiếu #1 · Ô 1 nhận phiếu mới #4",
		"Biên nhận hiện đúng phiếu cũ và phiếu thay")
	_check(scene.current.board[0].id == 4 and scene.current.board[1] == initial[1] and scene.current.board[2] == initial[2],
		"Phiếu thay thế đúng ô, hai ô còn lại giữ nguyên")
	_check(scene.wallet == initial_gold + int(initial[0].reward) and scene.rice_stock == 0,
		"Thưởng và trừ kho đúng một lần theo engine")
	await _capture(screenshot_dir, size_key + "-da-giao.png")
	await create_timer(0.65).timeout
	_check(scene.starts == 1 and scene.frame() == -1 and not scene.receipt_line.text.is_empty(),
		"Dấu tự tắt, phần chữ biên nhận còn đọc được")

	_press(scene.board_button)
	_check(not scene.board_open and scene.frame() == -1, "Đóng bảng gỡ dấu")
	_press(scene.board_button)
	_check(scene.busy, "Mở lại gửi yêu cầu đọc trạng thái")
	await _settle(scene)
	_check(scene.board_open and scene.current.board[0].id == 4, "Mở lại vẫn đúng phiếu thay thế #4")
	_check(scene.starts == 1 and scene.frame() == -1 and scene.receipt_line.text.is_empty(),
		"Mở lại không phát lại dấu hay biên nhận")
	_check(scene.wallet == initial_gold + int(initial[0].reward) and scene.rice_stock == 0,
		"Mở lại không cộng thưởng hoặc trừ kho lần hai")
	await _capture(screenshot_dir, size_key + "-mo-lai.png")

	print("HTX_LIVE %s: %d/%d" % [size_key, checks - failures, checks])
	quit(0 if failures == 0 else 1)
