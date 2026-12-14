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
var dragging := false
var pinching := false
var pressed := false
var start := Vector2.ZERO
var reduced := false

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT or what == NOTIFICATION_PAUSED:
		fingers.clear()
		pressed = false
		dragging = false
		pinching = false

var elapsed := 0.0
var birds: Array[Vector3] = []
var perch: Array[Vector3] = []
var walker := Node3D.new()
var limbs: Array[Node3D] = []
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
	_make_walker()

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

func _activate(index: int) -> void:
	if index == 0 and not harvest_job.is_empty():
		farm.job_requested.emit(harvest_job)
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
		b.reset_size()
		var at := camera.unproject_position(anchors[k]) - b.size * 0.5
		at.x = clampf(at.x, 61, maxf(61,screen.x - farm.sidebar - b.size.x - 6))
		at.y = clampf(at.y, 55, maxf(55, screen.y - 71 - b.size.y))
		b.position = at.round()
		b.visible = farm.sidebar == 0 and (zoom <= 1.01 or at.distance_to(camera.unproject_position(anchors[k])) < b.size.x)

func _input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		if event.pressed:
			fingers[event.index] = event.position
			if fingers.size() == 2:
				var pair := fingers.values()
				distance = pair[0].distance_to(pair[1])
				dragging = true
				pinching = true
		else:
			fingers.erase(event.index)
			if fingers.is_empty():
				pinching = false
	elif event is InputEventScreenDrag and fingers.has(event.index):
		fingers[event.index] = event.position
		if fingers.size() == 2:
			var pair := fingers.values()
			var current: float = pair[0].distance_to(pair[1])
			if current > 4 and distance > 4:
				_zoom_at(current / distance, (pair[0] + pair[1]) * 0.5)
			distance = current
			get_viewport().set_input_as_handled()
	elif event is InputEventMouseMotion and pressed and fingers.size() < 2:
		if start.distance_to(event.position) > 7:
			dragging = true
		if dragging and not pinching:
			pan += Vector2(-event.relative.x,event.relative.y) * camera.size / get_viewport().get_visible_rect().size.y
			fit()
			get_viewport().set_input_as_handled()
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and not event.pressed:
		pressed = false
		if dragging or pinching:
			dragging = false
			get_viewport().set_input_as_handled()

func _zoom_at(factor: float, at: Vector2) -> void:
	var screen := get_viewport().get_visible_rect().size
	var offset := at - Vector2(screen.x - farm.sidebar,screen.y) * 0.5
	var old := camera.size
	zoom = clampf(zoom * factor, 0.78, 2.75)
	fit()
	pan += Vector2(offset.x,-offset.y) * (old - camera.size) / screen.y
	fit()

func begin(event: InputEventMouseButton) -> void:
	if event.button_index == MOUSE_BUTTON_LEFT:
		start = event.position
		pressed = true
		dragging = fingers.size() > 1
	elif event.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
		_zoom_at(1.16 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 1/1.16, event.position)

func _notice(k: int, text: String, at: Vector3) -> void:
	notices[k].text = text
	anchors[k] = at

func update(data: Dictionary) -> void:
	var count := 0
	harvest_job = ""
	var first := Vector3.ZERO
	for plot in data.plots:
		if plot.mature and plot.species:
			if count == 0:
				first = farm.plot_position(plot)
				if str(plot.id) not in data.riceSlots and plot.species not in ["CROP_03", "CROP_05"]:
					harvest_job = "harvest:" + str(plot.id)
			count += 1
	_notice(0, "Thu · %d" % count if count else "", first + Vector3.UP * 0.94)
	for k in [1,2]:
		var ready := 0
		for row in (data.pond if k == 1 else data.coop):
			if row.stocked and row.mature:
				ready += 1
		_notice(k, (("Cá" if k == 1 else "Trứng") + " · " + str(ready)) if ready else "", farm.REGIONS[k] + Vector3.UP * (0.97 if k == 1 else 1.95))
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

func _make_walker() -> void:
	add_child(walker)
	var skin := Color("#ed9c61")
	var cloth := Color("#ce3e25")
	var dark := Color("#442735")
	_part(walker,"facets",Vector3(0,0.52,0),Vector3(0.52,0.54,0.39),cloth)
	_part(walker,"facets",Vector3(0,0.88,0),Vector3(0.55,0.54,0.49),skin)
	_part(walker,"facets",Vector3(0,0.94,-0.065),Vector3(0.58,0.57,0.45),dark)
	for side in [-1,1]:
		_part(walker,"facets",Vector3(side*0.11,0.91,0.225),Vector3(0.052,0.083,0.047),dark)
		for arm in [false,true]:
			var joint := Node3D.new()
			walker.add_child(joint)
			joint.position = Vector3(side * (0.26 if arm else 0.115),0.67 if arm else 0.39,0)
			limbs.append(joint)
			_part(joint,"facets",Vector3(0,-0.145,0),Vector3(0.18,0.36,0.19),cloth if arm else dark)
			_part(joint,"facets",Vector3(0,-0.30,0.045),Vector3(0.16,0.16,0.17) if arm else Vector3(0.21,0.15,0.32),skin if arm else Color("#743916"))
	_part(walker,"cone",Vector3.UP*1.23,Vector3(0.93,0.40,0.93),Color("#f1b344"))
	_part(walker,"prism",Vector3.UP*1.045,Vector3(0.92,0.045,0.92),Color("#ffda77"))
	_walk()

func _walk() -> void:
	var phase := elapsed * 0.52
	var stride := sin(elapsed * 7) * cos(phase)
	walker.position = Vector3(0,0.17+absf(stride)*0.045,0.51+sin(phase)*2.52)
	walker.rotation.y = PI * 0.5 * (1-smoothstep(-0.25,0.25,cos(phase)))
	for k in limbs.size():
		limbs[k].rotation.x = stride * (0.66 if k in [0,3] else -0.66)

func _process(delta: float) -> void:
	if reduced:
		return
	elapsed += minf(delta,0.1)
	farm.water.set_shader_parameter("clock",elapsed)
	_walk()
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
