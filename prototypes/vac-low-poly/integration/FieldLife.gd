extends Node3D
## Map gestures, anchored notices and cosmetic motion. The dispatcher owns time.
var farm
var camera: Camera3D
var ui := CanvasLayer.new()
var controls := VBoxContainer.new()
var notices: Array[Button] = []
var anchors: Array[Vector3] = []
var offer := ""
var harvest_job := ""
var preview := Node3D.new()
var zoom := 1.0
var pan := Vector2.ZERO
var home := Vector2.ZERO
var span := 14.9
var fingers := {}
var distance := 0.0
var midpoint := Vector2.ZERO
var dragging := false
var pinching := false
var pressed := false
var start := Vector2.ZERO
var reduced := false
var tending := false
var drag_limit := 0
var hold_at := 0
var trail: Array[String] = []
var drag_tool := ""
var trail_marks: Array[Label] = []
var last_point := Vector2.ZERO

func _clear_trail() -> void:
	hold_at = 0
	trail.clear()
	drag_tool = ""
	for mark in trail_marks:
		mark.queue_free()
	trail_marks.clear()
	if camera != null and is_inside_tree():
		_align()

func _trace(point: Vector2) -> void:
	# Sample between input events so a fast swipe cannot skip a bed.
	var steps := maxi(1, ceili(last_point.distance_to(point) / 6.0))
	for n in steps:
		if trail.size() >= drag_limit:
			break
		var at := last_point.lerp(point, float(n + 1) / steps)
		var plot: Dictionary = farm.plot_at(camera.project_ray_origin(at), camera.project_ray_normal(at))
		if plot.is_empty() or plot.id in trail:
			continue
		if plot.tool != drag_tool:
			continue
		trail.append(plot.id)
		var mark := Label.new()
		mark.mouse_filter = Control.MOUSE_FILTER_IGNORE
		mark.text = str(trail.size())
		mark.add_theme_font_size_override("font_size", 18)
		mark.add_theme_constant_override("outline_size", 6)
		mark.add_theme_color_override("font_outline_color", Color("#18563c"))
		ui.add_child(mark)
		mark.position = camera.unproject_position(farm.plot_position(plot)) - mark.get_minimum_size() * .5
		trail_marks.append(mark)
	last_point = point

func _hold_plot() -> void:
	if hold_at == 0 or Time.get_ticks_msec() < hold_at:
		return
	hold_at = 0
	if not pressed or dragging or pinching:
		return
	var plot: Dictionary = farm.plot_at(camera.project_ray_origin(start), camera.project_ray_normal(start))
	if plot.is_empty() or plot.get("tool", "NONE") == "NONE":
		return
	drag_tool = plot.tool
	last_point = start
	_trace(start)
	_align()

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT or what == NOTIFICATION_PAUSED:
		_clear_trail()
		fingers.clear()
		pressed = false
		dragging = false
		pinching = false

var elapsed := 0.0
var birds: Array[Vector3] = []
var perch: Array[Vector3] = []
var walker := preload("./Farmer.gd").new()
var crowns: Array[Node3D] = []

func _ready() -> void:
	farm = get_parent()
	camera = farm.camera
	add_child(ui)
	add_child(preview)
	ui.add_child(controls)
	controls.position = Vector2(12, 66)
	for text in ["+", "−", "1×"]:
		var b := _button(text)
		b.custom_minimum_size = Vector2(44, 44)
		b.add_theme_font_size_override("font_size", 17 if text == "1×" else 21)
		controls.add_child(b)
		b.pressed.connect(_camera_button.bind(text))
	for index in 5:
		var b := _button("")
		if index < 4:
			b.draw.connect(_draw_product.bind(b,index))
			for state in ["normal","hover","pressed","focus"]:
				b.get_theme_stylebox(state).content_margin_left = 37
		ui.add_child(b)
		b.pressed.connect(_activate.bind(index))
		b.hide()
		notices.append(b)
		anchors.append(Vector3.ZERO)
	for hen in farm.hens:
		birds.append(hen.position)
	for fish in farm.fish:
		perch.append(fish.position)
	add_child(walker)
	walker.build(farm.meshes)

func _button(text: String) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size.y = 44
	b.add_theme_font_size_override("font_size", 14)
	for state in ["normal","hover","pressed","focus"]:
		var style := StyleBoxFlat.new()
		style.bg_color = Color("#194f40") if state == "normal" else Color("#087b63")
		style.set_corner_radius_all(15)
		style.set_border_width_all(2)
		style.border_color = Color("#ffedb2")
		style.content_margin_left = 9
		style.content_margin_right = 9
		style.shadow_size = 3
		style.shadow_color = Color("#38221460")
		b.add_theme_stylebox_override(state, style)
	return b

func _draw_product(b: Button, k: int) -> void:
	var c := Vector2(21,22)
	var dark := Color("#67401c")
	var cream := Color("#fff5cf")
	var gold := Color("#ffbd38")
	if k == 0:
		b.draw_line(c+Vector2(-7,11),c+Vector2(5,-11),cream,2,true)
		for side in [-1,1]:
			for j in 3:
				var p := c + Vector2((j-1)*3+side*4,(1-j)*6)
				b.draw_circle(p,3.4,dark)
				b.draw_circle(p,2.7,gold if side == 1 else cream)
	elif k == 1:
		b.draw_colored_polygon(PackedVector2Array([c+Vector2(2,0),c+Vector2(12,-8),c+Vector2(12,8)]),Color("#f69338"))
		b.draw_circle(c-Vector2(3,0),8,Color("#58d9f0"))
		b.draw_circle(c-Vector2(6,2),2.6,Color.WHITE)
		b.draw_circle(c-Vector2(6,2),1.4,dark)
	elif k == 2:
		b.draw_circle(c+Vector2(0,2),9,Color("#eda956"))
		b.draw_circle(c-Vector2(0,3),7,cream)
		b.draw_circle(c,7,cream)
	elif k == 3:
		b.draw_circle(c+Vector2(0,1),10,Color("#6cd4dc"))
		b.draw_line(c-Vector2(10,2),c+Vector2(10,-2),cream,6,true)
		for j in [-1,1]:
			b.draw_line(c+Vector2(4*j,-8),c+Vector2(4*j-1,-13),cream,2,true)

var stock_rows: Array = []

func visit(id: String, action := "harvest") -> bool:
	if reduced:
		return false
	for k in stock_rows.size():
		for n in stock_rows[k].size():
			if stock_rows[k][n].id == id:
				tending = true
				_align()
				walker.chore = ("fish" if k == 0 else "egg") if action == "harvest" else "release"
				var x := perch[n].x if k == 0 else birds[n].x
				walker.go(Vector3(x, .145, .43 if k == 0 else -.83), 0 if k == 0 else PI, true)
				return true
	for plot in farm.last_crops:
		if plot.id == id:
			tending = true
			_align()
			walker.chore = action
			var at: Vector3 = farm.plot_position(plot)
			walker.go(Vector3(at.x, .145, at.z - farm.CELL.z * .5), 0, true)
			return true
	return false

func walk_to(ray: Vector3, direction: Vector3) -> void:
	if reduced:
		return
	var at = Plane(Vector3.UP, .145).intersects_ray(ray, direction)
	if at == null:
		return
	if absf(at.x) < .48 and at.z > -2.1 and at.z < 5.5:
		walker.go(at, 0, false)
	elif at.x > 0 and at.x < 4.1 and at.z > -.95 and at.z < .48:
		walker.go(at, 0, false)

func pick_animal(point: Vector2) -> bool:
	var best := clampf(get_viewport().get_visible_rect().size.y * .48 / camera.size, 20, 44)
	var id := ""
	for k in stock_rows.size():
		for n in stock_rows[k].size():
			var model: Node3D = farm.fish[n] if k == 0 else farm.hens[n]
			var at := model.position + Vector3.UP * (.0 if k == 0 else .32)
			var gap := point.distance_to(camera.unproject_position(at))
			if k == 1 and farm.eggs[n].visible:
				gap = minf(gap, point.distance_to(camera.unproject_position(farm.eggs[n].position)))
			if model.visible and gap < best:
				best = gap
				id = stock_rows[k][n].id
	if id.is_empty():
		return false
	farm.job_requested.emit("animal:" + id)
	return true

func _activate(index: int) -> void:
	if index == 0 and not harvest_job.is_empty():
		farm.job_requested.emit(harvest_job)
	elif index in [1,2] and not stock_rows.is_empty():
		var rows: Array = stock_rows[index - 1]
		var chosen: Dictionary = rows[0]
		for row in rows:
			if row.mature:
				chosen = row
				break
			if not row.stocked and chosen.stocked:
				chosen = row
		farm.job_requested.emit("animal:" + str(chosen.id))
	elif index == 4:
		if not offer.is_empty():
			farm.job_requested.emit(offer)
	else:
		farm._pick_region([0,1,2,4][index])

func _camera_button(text: String) -> void:
	if text == "1×":
		zoom = 1.0
		pan = Vector2.ZERO
	else:
		zoom = clampf(zoom * (1.25 if text == "+" else 0.8), 0.78, 2.75)
	fit()

func fit() -> void:
	var screen := get_viewport().get_visible_rect().size
	var w := maxf(1, screen.x - farm.sidebar)
	var h := maxf(1, screen.y)
	camera.size = maxf(9.55 * h / maxf(h - 68,1), span * h / w) / zoom
	_apply_camera(h)

func _apply_camera(h: float) -> void:
	pan = pan.clamp(Vector2(-9,-6), Vector2(7,5))
	camera.h_offset = home.x + pan.x + farm.sidebar * camera.size / (2*h)
	camera.v_offset = home.y + pan.y - 0.19
	_align()

func _align() -> void:
	var screen := get_viewport().get_visible_rect().size
	for k in notices.size():
		var b := notices[k]
		if b.text.is_empty():
			b.hide()
			continue
		var anchor := camera.unproject_position(anchors[k])
		var at := anchor - b.size * 0.5
		at.x = clampf(at.x, 61, maxf(61,screen.x - farm.sidebar - b.size.x - 6))
		at.y = clampf(at.y, 55, maxf(55, screen.y - 71 - b.size.y))
		b.position = at.round()
		b.visible = trail.is_empty() and (k != 0 or not tending) and farm.sidebar == 0 and (zoom <= 1.01 or at.distance_to(anchor) < b.size.x)

func _start_pair() -> void:
	_clear_trail()
	var pair := fingers.values()
	distance = pair[0].distance_to(pair[1])
	midpoint = (pair[0] + pair[1]) * 0.5
	dragging = true
	pinching = true

func _on_map(at: Vector2) -> bool:
	var screen := get_viewport().get_visible_rect().size
	return at.x < screen.x - farm.sidebar and at.y < screen.y - 68 and not controls.get_global_rect().has_point(at)

func _input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		if event.pressed:
			if not _on_map(event.position):
				return
			fingers[event.index] = event.position
			if fingers.size() == 2:
				_start_pair()
		else:
			fingers.erase(event.index)
			if fingers.size() == 2:
				_start_pair()
			elif fingers.is_empty():
				pinching = false
	elif event is InputEventScreenDrag and fingers.has(event.index):
		var previous: Vector2 = fingers[event.index]
		fingers[event.index] = event.position
		if fingers.size() == 2:
			var pair := fingers.values()
			var current: float = pair[0].distance_to(pair[1])
			var center: Vector2 = (pair[0] + pair[1]) * 0.5
			if current > 4 and distance > 4:
				_zoom_at(current / distance, midpoint, center - midpoint)
			midpoint = center
			distance = current
			get_viewport().set_input_as_handled()
		elif pinching and fingers.size() == 1:
			# Continue panning with either remaining finger, without a synthetic click.
			_pan_by(event.position - previous)
			get_viewport().set_input_as_handled()
	elif event is InputEventMouseMotion and pressed and fingers.size() < 2:
		_hold_plot()
		if not trail.is_empty():
			_trace(event.position)
			get_viewport().set_input_as_handled()
			return
		if start.distance_to(event.position) > 7:
			dragging = true
		if dragging and not pinching:
			_pan_by(event.relative)
			get_viewport().set_input_as_handled()
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and not event.pressed:
		pressed = false
		hold_at = 0
		if not trail.is_empty():
			_trace(event.position)
			var job := "plot:" + ",".join(trail)
			_clear_trail()
			get_viewport().set_input_as_handled()
			farm.job_requested.emit(job)
			return
		if dragging or pinching:
			dragging = false
			get_viewport().set_input_as_handled()

func _pan_by(movement: Vector2) -> void:
	var h := get_viewport().get_visible_rect().size.y
	pan += Vector2(-movement.x, movement.y) * camera.size / h
	_apply_camera(h)

func _zoom_at(factor: float, at: Vector2, movement := Vector2.ZERO) -> void:
	var screen := get_viewport().get_visible_rect().size
	var offset := at - Vector2(screen.x - farm.sidebar,screen.y) * 0.5
	var old := camera.size
	var previous_zoom := zoom
	zoom = clampf(zoom * factor, 0.78, 2.75)
	camera.size = old * previous_zoom / zoom
	pan += Vector2(offset.x,-offset.y) * (old - camera.size) / screen.y
	_pan_by(movement)

func begin(event: InputEventMouseButton) -> void:
	if event.button_index == MOUSE_BUTTON_LEFT:
		if farm.sidebar == 0 and drag_limit > 0 and _on_map(event.position):
			hold_at = Time.get_ticks_msec() + 320
		start = event.position
		pressed = true
		dragging = fingers.size() > 1
	elif event.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
		_zoom_at(1.16 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 1/1.16, event.position)

func _notice(k: int, text: String, at: Vector3) -> void:
	if notices[k].text != text:
		notices[k].text = text
		notices[k].reset_size()
	anchors[k] = at

func update(data: Dictionary) -> void:
	drag_limit = int(data.get("dragLimit", 0))
	var count := 0
	harvest_job = ""
	var first := Vector3.ZERO
	for plot in data.plots:
		if plot.mature and plot.species:
			if count == 0:
				first = farm.plot_position(plot)
				if str(plot.id) not in data.riceSlots and plot.species == "CROP_01":
					harvest_job = "harvest:" + str(plot.id)
			count += 1
	_notice(0, "Thu · %d" % count if count else "", first + Vector3.UP * 0.94)
	stock_rows = [data.pond, data.coop]
	for k in [1,2]:
		var ready := 0
		for row in (data.pond if k == 1 else data.coop):
			if row.stocked and row.mature:
				ready += 1
		_notice(k, (("Cá" if k == 1 else "Trứng") + " · " + str(ready)) if ready else ("Ao" if k == 1 else "Chuồng"), Vector3(4.76, .89, 2.88) if k == 1 else farm.COOP_ORIGIN + Vector3.UP * 2.26)
	_notice(3, ("Nhận canh" if data.kitchen.isSoup else "Nhận cơm") if data.kitchen.state == "ready" else "", farm.KITCHEN_ORIGIN + Vector3.UP * 1.62)
	var next: String = data.expansion.id if data.expansion != null else ""
	if next != offer or span == 14.9:
		offer = next
		_expansion(data)
	fit()

func _expansion(data: Dictionary) -> void:
	for child in preview.get_children():
		child.queue_free()
	var large: bool = data.expansion == null or data.expansion.id != "reclaim:0"
	span = 22.2 if large else 17.8
	home = Vector2(-2.6,-0.58) if large else Vector2(-1.15,0)
	if offer.is_empty():
		_notice(4,"",Vector3.ZERO)
		return
	var from := Vector3.INF
	var to := -Vector3.INF
	for tile in data.expansion.tiles:
		var pos: Vector3 = farm.plot_position(tile)
		from = from.min(pos)
		to = to.max(pos)
		for side in [-1,1]:
			for axis in [Vector3.RIGHT, Vector3.BACK]:
				var shift: Vector3 = axis * farm.CELL * side
				var neighbor := false
				for other in data.expansion.tiles:
					if (pos + shift).distance_to(farm.plot_position(other)) < 0.01:
						neighbor = true
						break
				if not neighbor:
					var length := Vector3(0.055,0.04,1.2) if axis == Vector3.RIGHT else Vector3(1.0,0.04,0.055)
					_part(preview,"box",pos + shift * 0.48,length,Color("#fff4bd"))
	var center := (from + to) * 0.5
	_notice(4,"Mua đất · +%d ô" % data.expansion.tiles.size(),center)
	notices[4].tooltip_text = "%d vàng · %d thể lực" % [data.expansion.gold,data.expansion.stamina]

var paints := {}
func _part(parent: Node3D, shape: String, pos: Vector3, size: Vector3, tint: Color) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	part.mesh = farm.meshes[shape]
	if not paints.has(tint):
		var material := StandardMaterial3D.new()
		material.albedo_color = tint
		paints[tint] = material
	part.material_override = paints[tint]
	part.position = pos
	part.scale = size
	parent.add_child(part)
	return part

func _process(delta: float) -> void:
	_hold_plot()
	if reduced:
		return
	elapsed += minf(delta,0.1)
	farm.water.set_shader_parameter("clock",elapsed)
	walker.advance(elapsed, minf(delta, .1))
	if tending and walker.working <= 0:
		tending = false
		_align()
	for k in birds.size():
		var t := elapsed * 1.5 + k * 2.7
		var bird: Node3D = farm.hens[k]
		bird.position = birds[k] + Vector3(sin(t)*0.31,absf(sin(4*t))*0.028,cos(t)*0.13)
		bird.rotation.y = sin(t) * 1.5
		bird.rotation.x = pow(maxf(0,sin(2*t)),6)*0.45
	for k in perch.size():
		var t := elapsed * 0.95 + k*2.1
		var fish: Node3D = farm.fish[k]
		fish.position = perch[k] + Vector3(cos(t)*0.36,0.017*sin(3*t),sin(t)*0.38)
		fish.rotation.y = -t-PI/2 + 0.1*sin(t*9)
	for k in crowns.size():
		crowns[k].rotation.z = 0.046 * sin(elapsed*1.85 + k)
