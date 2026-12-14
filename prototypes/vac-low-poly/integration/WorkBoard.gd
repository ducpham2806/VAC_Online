extends CanvasLayer

signal dismissed

const PAPER := Color("#fff0d1")
const INK := Color("#513321")
# Font Web thiếu emoji trong thông báo dùng chung với Phaser.
var result_icons := RegEx.create_from_string("[\\x{1F000}-\\x{1FAFF}\\x{2600}-\\x{27BF}\\x{FE0F}]")
var request: Node
var heading: Label
var summary: Label
var feedback: Label
var group_select: OptionButton
var job_select: OptionButton
var mixes: HBoxContainer
var choices: Array[OptionButton] = []
var detail: Label
var run: Button
var close: Button
var retry: Button
var requested_job := ""
var life
var walked := false
signal step_completed
var selection := PackedStringArray()
var jobs_left: Array[String] = []
var total := 0
var done := 0
var finishing := false
var pending_action := {}
var shade := ColorRect.new()
var travel := CenterContainer.new()
var cancel_walk: Button
var tile_id := ""
var completed_tile := ""
var animal_price := 0
var plot_choices: HBoxContainer
var plot_jobs: Array[Dictionary] = []
var plot_index := 0
var tile_info := ""
const SEEDS := {"CROP_01":"Lúa", "CROP_02":"Rau Muống", "CROP_03":"Ngô Nếp", "CROP_04":"Hành Lá", "CROP_05":"Cải Xanh"}
const ACTIONS := {"water":"Tưới nước", "mud":"Bón bùn", "harvest":"Thu hoạch"}
var pending_confirm := ""
var snapshot: Dictionary = {}
var last_ok := false
var busy := false

func _plain(text: String) -> String:
	# Giữ đơn vị khi biểu tượng đứng một mình. Tên vật liệu đã có trong chi phí.
	var message := text.replace("🪙", "vàng").replace("⚡", "thể lực").replace("💎", "ngọc")
	message = message.replace("🪵 Gỗ", "Gỗ").replace("🪨 Đá", "Đá").replace("🪵", "gỗ").replace("🪨", "đá")
	return result_icons.sub(message, "", true).replace("  ", " ").strip_edges()

func _ready() -> void:
	set_process(false)
	shade.color = Color(0.20, 0.13, 0.08, 0.60)
	add_child(shade)
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var center := CenterContainer.new()
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	shade.add_child(center)
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var panel := PanelContainer.new()
	panel.custom_minimum_size.x = 648
	panel.add_theme_stylebox_override("panel", _fill(PAPER, 14, 15))
	center.add_child(panel)
	var body := VBoxContainer.new()
	body.add_theme_constant_override("separation", 6)
	panel.add_child(body)
	heading = _label("Việc nông trại", 22)
	body.add_child(heading)
	summary = _label("", 15)
	body.add_child(summary)
	group_select = OptionButton.new()
	_style(group_select, false)
	group_select.item_selected.connect(func(_index: int) -> void: _update_jobs())
	body.add_child(group_select)
	job_select = OptionButton.new()
	_style(job_select, false)
	job_select.fit_to_longest_item = false
	job_select.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	job_select.item_selected.connect(func(_index: int) -> void: _show_job())
	body.add_child(job_select)
	if requested_job.begins_with("plot:") or requested_job.begins_with("animal:"):
		selection = requested_job.get_slice(":", 1).split(",")
		tile_id = selection[0]
		group_select.hide()
		job_select.hide()
		plot_choices = HBoxContainer.new()
		plot_choices.add_theme_constant_override("separation", 6)
		body.add_child(plot_choices)
	mixes = HBoxContainer.new()
	body.add_child(mixes)
	mixes.visible = tile_id.is_empty()
	detail = _label("", 14)
	body.add_child(detail)
	feedback = _label("", 14)
	body.add_child(feedback)
	var actions := HBoxContainer.new()
	actions.alignment = BoxContainer.ALIGNMENT_END
	actions.add_theme_constant_override("separation", 7)
	body.add_child(actions)
	retry = _button("Thử lại", func() -> void: _send({}), false)
	run = _button("Thực hiện", _execute)
	close = _button("Đóng", func() -> void: dismissed.emit(), false)
	for control in [retry, run, close]:
		actions.add_child(control)
	if not tile_id.is_empty():
		run.custom_minimum_size.x = 148
		close.custom_minimum_size.x = 94
	# Keep map input blocked while showing the walking farmer.
	add_child(travel)
	travel.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	travel.anchor_bottom = 0
	travel.offset_bottom = 72
	cancel_walk = _button("", _cancel_walk)
	travel.add_child(cancel_walk)
	travel.hide()
	retry.hide()
	close.grab_focus()
	var web := get_node_or_null("/root/P2Web")
	request = web.create_request() if web != null else HTTPRequest.new()
	request.timeout = 4.0
	request.request_completed.connect(_receive)
	add_child(request)
	_send({})

func _build_mix_slots(count: int) -> void:
	for _position in count:
		var choice := OptionButton.new()
		_style(choice, false)
		choice.fit_to_longest_item = false
		choice.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		choice.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		choices.append(choice)
		mixes.add_child(choice)

func _label(caption: String, points: int) -> Label:
	var control := Label.new()
	control.text = caption
	control.add_theme_color_override("font_color", INK)
	control.add_theme_font_size_override("font_size", points)
	control.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return control

func _fill(tint: Color, radius: int, padding: float) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = tint
	style.set_corner_radius_all(radius)
	for side in [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM]:
		style.set_content_margin(side, padding)
	return style

func _style(control: BaseButton, primary: bool) -> void:
	var tint := Color("#794a32") if primary else Color("#e9d3ae")
	for key in ["font_color", "font_hover_color", "font_focus_color", "font_pressed_color"]:
		control.add_theme_color_override(key, PAPER if primary else INK)
	control.add_theme_stylebox_override("normal", _fill(tint, 8, 8))
	control.add_theme_stylebox_override("hover", _fill(tint.lightened(0.08), 8, 8))
	control.add_theme_stylebox_override("pressed", _fill(tint.darkened(0.08), 8, 8))
	control.custom_minimum_size.y = 44

func _button(title: String, action: Callable, primary := true) -> Button:
	var control := Button.new()
	control.text = title
	control.pressed.connect(action)
	_style(control, primary)
	return control

func _send(payload: Dictionary) -> void:
	if busy:
		return
	busy = true
	last_ok = false
	retry.hide()
	feedback.text = "Đang gửi thao tác…"
	_controls()
	var port := OS.get_environment("VAC_P2_EGGS_PORT")
	var url := "http://127.0.0.1:%s/work" % (port if not port.is_empty() else "8800")
	var error: Error = request.request(url) if payload.is_empty() else request.request(
		url + "/run", ["Content-Type: application/json"], HTTPClient.METHOD_POST, JSON.stringify(payload))
	if error != OK:
		_failed()

func _receive(result: int, code: int, _headers: PackedStringArray, content: PackedByteArray) -> void:
	var decoded := JSON.new()
	if result != HTTPRequest.RESULT_SUCCESS or code != 200 or decoded.parse(content.get_string_from_utf8()) != OK or not decoded.data is Dictionary:
		_failed()
		return
	var previous := maxi(0, group_select.selected)
	if walked and not decoded.data.get("ok", false):
		life.walker.abandon_task()
	if decoded.data.get("ok", false) and total == 0:
		var action: String = selected_job().get("id", "")
		if action.get_slice(":", 0) in ["plant", "harvest", "water", "mud"]:
			completed_tile = action.get_slice(":", 1)
	snapshot = decoded.data
	if choices.is_empty() and tile_id.is_empty():
		_build_mix_slots(int(snapshot.potMax))
	busy = false
	last_ok = snapshot.get("ok", false)
	if total > 0:
		if last_ok:
			done += 1
			step_completed.emit()
			if not jobs_left.is_empty():
				busy = true
				if life.reduced:
					_next_job.call_deferred()
				else:
					finishing = true
					cancel_walk.disabled = false
					cancel_walk.text = "Đã làm %d/%d ô     ×  Hủy phần còn lại" % [done, total]
					set_process(true)
				return
		_end_queue(_plain(snapshot.get("message", "")) if not last_ok else "")
		return
	feedback.text = _plain(snapshot.get("message", ""))
	feedback.visible = not feedback.text.is_empty()
	summary.text = "%d ô ruộng · %d vàng · %d thể lực · Gỗ %d · Đá %d · Bùn %d" % [
		snapshot.fields, snapshot.gold, snapshot.stamina, snapshot.wood, snapshot.stone, snapshot.mud,
	]
	heading.text = "Việc nông trại · Thử Chương 2" if snapshot.has("chapter2") else "Việc nông trại"
	if not tile_id.is_empty():
		if requested_job.begins_with("animal:"):
			if last_ok and completed_tile == tile_id:
				busy = true
				_controls()
				dismissed.emit()
			else:
				_render_animal()
		else:
			_render_plot()
		return
	group_select.clear()
	for group in snapshot.groups:
		group_select.add_item(group.name)
	group_select.select(previous)
	_update_jobs()
	if not requested_job.is_empty():
		var target := requested_job
		requested_job = ""
		for group in snapshot.groups.size():
			var jobs: Array = snapshot.groups[group].jobs
			for index in jobs.size():
				if jobs[index].id == target:
					group_select.select(group)
					_update_jobs()
					job_select.select(index)
					_show_job()
					if target.begins_with("reclaim:") and jobs[index].get("confirm") != null:
						pending_confirm = target
						run.text = "Xác nhận mua"
					return
		feedback.text = "Ô đất đã thay đổi. Đóng bảng để cập nhật."
		feedback.show()
		run.hide()

func _select_animal(id: String) -> void:
	if busy:
		return
	tile_id = id
	feedback.hide()
	_render_animal()

func _render_animal() -> void:
	for child in plot_choices.get_children():
		plot_choices.remove_child(child)
		child.queue_free()
	plot_jobs.clear()
	pending_confirm = ""
	run.hide()
	detail.text = "Ô đã thay đổi. Đóng bảng để cập nhật."
	var selected: Dictionary = {}
	for row in snapshot.livestock:
		if row.id == tile_id:
			selected = row
	if selected.is_empty():
		_controls()
		return
	var pond: bool = selected.region == "pond"
	heading.text = ("Ao cá rô" if pond else "Chuồng Gà Ri") + " · Ô %d" % selected.number
	for row in snapshot.livestock:
		if row.region != selected.region:
			continue
		var state := "Trống"
		if row.locked:
			state = "Cần sửa"
		elif row.stocked:
			state = "Thu cá" if pond else "Nhặt trứng"
			if not row.mature:
				state = "Còn %d phút" % row.minutes
		var b := _button("Ô %d · %s" % [row.number, state], _select_animal.bind(row.id), row.id == tile_id)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		plot_choices.add_child(b)
	var target := ("harvest:" if selected.stocked else "plant:") + tile_id
	if selected.locked:
		target = "repair:COOP"
		run.text = "Xác nhận sửa chuồng"
	elif selected.stocked:
		detail.text = "Còn %d lứa" % selected.cycles
		if not selected.mature:
			detail.text += " · Dùng bảng Việc để tiến đến mốc tiếp theo."
			_controls()
			return
		run.text = "Thu cá" if pond else "Nhặt trứng"
	else:
		animal_price = int(selected.price)
		run.text = "Thả cá rô" if pond else "Thả Gà Ri"
		detail.text = "Giá giống · %d vàng" % animal_price
		if snapshot.gold < animal_price:
			detail.text += " · Chưa đủ vàng"
	for group in snapshot.groups:
		for job in group.jobs:
			if job.id == target:
				if job.get("confirm") != null:
					detail.text = _plain(job.confirm) + " Bản đồ hiện 2 ô đầu."
					pending_confirm = target
				plot_jobs.append(job)
				run.show()
	_controls()

func _render_plot() -> void:
	for child in plot_choices.get_children():
		plot_choices.remove_child(child)
		child.queue_free()
	plot_jobs.clear()
	plot_index = 0
	var tile := {}
	for row in snapshot.plots:
		if row.id == tile_id:
			tile = row
			break
	heading.text = "Ô đất đã thay đổi" if tile.is_empty() else "Ô %d  ·  %s" % [tile.number, tile.crop if tile.crop != null else "Chọn giống"]
	summary.text = "%d vàng   ·   %d thể lực   ·   %d bùn" % [snapshot.gold, snapshot.stamina, snapshot.mud]
	detail.text = "Mẹo · Giữ rồi kéo qua các luống để làm nhiều ô." if last_ok else "Đóng để cập nhật bản đồ."
	if not tile.is_empty() and not last_ok:
		var options := {}
		for group in snapshot.groups:
			for job in group.jobs:
				var parts: PackedStringArray = job.id.split(":")
				if parts.size() < 2 or parts[1] != tile_id:
					continue
				if parts[0] == "plant" and parts.size() == 3 and tile.crop == null:
					options[parts[2]] = job
				elif parts[0] in ACTIONS and (parts[0] != "harvest" or tile.mature):
					options[parts[0]] = job
		for key in (SEEDS if tile.crop == null else ACTIONS):
			if not options.has(key):
				continue
			var caption: String = ACTIONS.get(key,"")
			if tile.crop == null:
				caption = "%s\n%d vàng" % [SEEDS[key], snapshot.seedPrices[key]]
			var b := _button(caption, _choose_plot.bind(plot_jobs.size()), false)
			b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			b.add_theme_font_size_override("font_size", 15)
			b.custom_minimum_size.y = 64
			plot_choices.add_child(b)
			plot_jobs.append(options[key])
		if tile.crop == null:
			tile_info = "Chưa có giống phù hợp."
		else:
			tile_info = "Đã chín · Sẵn sàng thu hoạch" if tile.mature else "Đang lớn · Còn %d phút" % int(tile.minutes)
		detail.text = tile_info
	plot_choices.visible = not plot_jobs.is_empty()
	run.visible = not plot_jobs.is_empty()
	detail.show()
	if not plot_jobs.is_empty():
		_choose_plot(0)
	_controls()

func _choose_plot(index: int) -> void:
	if busy:
		return
	plot_index = index
	for k in plot_jobs.size():
		var b: Button = plot_choices.get_child(k)
		var selected := k == index
		var color := Color("#19624b") if selected else Color("#e9d3ae")
		b.add_theme_stylebox_override("normal", _fill(color, 8, 8))
		b.add_theme_stylebox_override("hover", _fill(color.lightened(0.07), 8, 8))
		for state in ["font_color", "font_hover_color"]:
			b.add_theme_color_override(state, PAPER if selected else INK)
	var parts: PackedStringArray = plot_jobs[index].id.split(":")
	if parts[0] == "plant":
		var price: int = snapshot.seedPrices[parts[2]]
		detail.text = "Sau khi gieo còn %d vàng" % (snapshot.gold-price) if snapshot.gold >= price else "Thiếu %d vàng" % (price-snapshot.gold)
		run.text = "Gieo " + SEEDS[parts[2]]
	else:
		detail.text = tile_info
		if parts[0] == "mud" and snapshot.mud < 1:
			detail.text = "Chưa có bùn. Vét bùn ở Ao trước khi bón."
		run.text = ACTIONS[parts[0]]
	if selection.size() > 1:
		jobs_left.clear()
		var available := {}
		for group in snapshot.groups:
			for job in group.jobs:
				available[job.id] = true
		for id in selection:
			var candidate := parts.duplicate()
			candidate[1] = id
			var key := ":".join(candidate)
			if available.has(key):
				jobs_left.append(key)
		heading.text = "Làm theo lượt · %d/%d ô phù hợp" % [jobs_left.size(), selection.size()]
		if parts[0] == "plant":
			var cost: int = snapshot.seedPrices[parts[2]] * jobs_left.size()
			detail.text = "Tổng %d vàng · " % cost + ("Còn %d vàng" % (snapshot.gold - cost) if snapshot.gold >= cost else "Thiếu %d vàng" % (cost - snapshot.gold))
		elif parts[0] == "mud":
			detail.text = "Cần %d bùn · Có %d" % [jobs_left.size(), snapshot.mud]
	_controls()

func _end_queue(reason: String) -> void:
	total = 0
	jobs_left.clear()
	busy = false
	travel.hide()
	shade.show()
	plot_jobs.clear()
	plot_choices.hide()
	run.hide()
	heading.text = "Đã làm %d ô" % done
	summary.text = "%d vàng · %d bùn" % [snapshot.gold, snapshot.mud]
	detail.text = "Đóng để trở về bản đồ."
	feedback.text = reason
	feedback.visible = not reason.is_empty()
	_controls()
	close.grab_focus()

func _next_job() -> void:
	var id := jobs_left.pop_front() as String
	tile_id = id.get_slice(":", 1)
	busy = false
	_start_action({"id": id, "ingredients": [], "confirmed": false})

func _failed() -> void:
	total = 0
	jobs_left.clear()
	selection = PackedStringArray([tile_id])
	travel.hide()
	shade.show()
	if walked:
		life.walker.abandon_task()
	busy = false
	snapshot.clear()
	retry.show()
	feedback.show()
	feedback.text = "Chưa đọc được việc nông trại."
	_controls()

func _update_jobs() -> void:
	job_select.clear()
	for job in snapshot.groups[group_select.selected].jobs:
		job_select.add_item(_plain(job.label) if str(job.id).begins_with("path:2:") else job.label)
		job_select.set_item_metadata(job_select.item_count - 1, job)
	if job_select.item_count > 0:
		job_select.select(0)
	_show_job()

func _show_job() -> void:
	var job := selected_job()
	pending_confirm = ""
	run.text = "Thực hiện"
	detail.text = _plain(str(job.get("confirm", "")))
	mixes.visible = job.get("pot", false)
	if mixes.visible:
		detail.text = "Canh Cải đã có trong sổ tay." if snapshot.potKnown else "Chọn các nguyên liệu đang có để thử."
		for choice in choices:
			choice.clear()
			choice.add_item("Để trống")
			for ingredient in snapshot.ingredients:
				choice.add_item("%s (%d)" % [ingredient.name, int(ingredient.have)])
				choice.set_item_metadata(choice.item_count - 1, ingredient.id)
			choice.select(0)
	job_select.show()
	run.show()
	if snapshot.has("chapter2") and snapshot.groups[group_select.selected].name == "Gia Phả":
		var chapter: Dictionary = snapshot.chapter2
		var counts: PackedStringArray = []
		for goal in chapter.goals:
			counts.append("%s %d/%d" % [_plain(goal.label), goal.have, goal.target])
		var hint: String = chapter.lock
		if chapter.claimed:
			hint = "Đã nhận thưởng"
		elif chapter.choice != null:
			hint = "Đã chọn biếu" if chapter.choice == "EMP" else "Đã chọn bán"
		elif hint.is_empty():
			hint = "Chọn hướng riêng cho Chương 2"
		job_select.visible = job_select.item_count > 0
		run.visible = job_select.visible
		detail.text = "Chương 2 · Cấp %d (cần %d) · %d/%d mục tiêu · %s\n%s" % [
			chapter.level, chapter.minLevel, chapter.done, chapter.goals.size(), hint, "   ·   ".join(counts)]
	detail.visible = not detail.text.is_empty()
	_controls()

func _controls() -> void:
	var inactive := snapshot.is_empty() or busy
	group_select.disabled = inactive
	job_select.disabled = inactive or job_select.item_count == 0
	run.disabled = job_select.disabled
	if not tile_id.is_empty() and plot_choices != null:
		for option in plot_choices.get_children():
			option.disabled = inactive
		run.disabled = inactive or plot_jobs.is_empty()
		if not run.disabled:
			var parts: PackedStringArray = plot_jobs[plot_index].id.split(":")
			if parts[0] == "plant" and parts.size() == 2:
				run.disabled = snapshot.gold < animal_price
			elif parts[0] == "plant":
				run.disabled = snapshot.gold < snapshot.seedPrices[parts[2]] * maxi(1, jobs_left.size())
			elif parts[0] == "mud":
				run.disabled = snapshot.mud < maxi(1, jobs_left.size())
	cancel_walk.disabled = busy and pending_action.is_empty() and not finishing
	close.disabled = busy
	for choice in choices:
		choice.disabled = inactive

func selected_job() -> Dictionary:
	if not tile_id.is_empty():
		return {} if plot_jobs.is_empty() else plot_jobs[plot_index]
	return {} if job_select.selected < 0 else job_select.get_selected_metadata()

func _execute() -> void:
	var job := selected_job()
	if busy or run.disabled or job.is_empty():
		return
	if job.get("confirm") != null and pending_confirm != job.id:
		pending_confirm = job.id
		run.text = "Xác nhận"
		return
	var selected: Array[String] = []
	if job.get("pot", false):
		for choice in choices:
			if choice.selected > 0:
				selected.append(str(choice.get_selected_metadata()))
	feedback.show()
	var payload := {"id": job.id, "ingredients": selected, "confirmed": pending_confirm == job.id}
	if selection.size() > 1 and not jobs_left.is_empty():
		total = jobs_left.size()
		done = 0
		_next_job()
		return
	_start_action(payload)

func _start_action(payload: Dictionary) -> void:
	var id: String = payload.id
	if life == null or tile_id.is_empty() or life.reduced or id == "repair:COOP":
		_send(payload)
		return
	if not life.visit(tile_id, id.get_slice(":", 0)):
		if total > 0:
			_end_queue("Ô đã thay đổi.")
			return
		feedback.text = "Ô đã thay đổi. Đóng bảng để cập nhật."
		return
	pending_action = payload
	busy = true
	_controls()
	shade.hide()
	cancel_walk.text = "Đang đi · " + run.text + "     ×  Hủy"
	if total > 0:
		cancel_walk.text = "%s · %d/%d     ×  Hủy" % [run.text, done + 1, total]
	travel.show()
	cancel_walk.grab_focus()
	set_process(true)

func _cancel_walk() -> void:
	if pending_action.is_empty() and not finishing:
		return
	set_process(false)
	pending_action = {}
	finishing = false
	jobs_left.clear()
	life.walker.abandon_task()
	dismissed.emit()

func _process(delta: float) -> void:
	# IntegratedFarm pauses map input while this board is open. Advance only
	# the actor until arrival, then hand the exact selection to the dispatcher.
	if pending_action.is_empty() and not finishing:
		return
	var step := minf(delta, .1)
	life.elapsed += step
	life.walker.advance(life.elapsed, step)
	if finishing:
		if life.walker.working <= 0:
			finishing = false
			set_process(false)
			_next_job()
		return
	if not life.walker.route.is_empty():
		return
	set_process(false)
	var payload := pending_action
	pending_action = {}
	walked = true
	if total == 0:
		travel.hide()
		shade.show()
	busy = false
	_send(payload)
