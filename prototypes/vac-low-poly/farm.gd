extends Node3D
## Farm overview. Geometry uses local art units.

signal room_requested(index: int)
signal inventory_requested
signal work_requested

var show_inventory := false
var inventory_button: Button
var work_button: Button

const MAP_SIDE := 12.8
const COOP_ORIGIN := Vector3(3.15, 0.14, -2.97)
const COOP_HITBOX := AABB(COOP_ORIGIN + Vector3(-1.18, 0, -0.87), Vector3(2.36, 1.59, 1.82))

const HTX_ORIGIN := Vector3(5.14, 0.14, -0.03)
const HTX_HITBOX := AABB(HTX_ORIGIN + Vector3(-0.71, 0, -0.59), Vector3(1.42, 1.63, 1.18))

const KITCHEN_ORIGIN := Vector3(-5.02, 0.14, -0.62)
const KITCHEN_HITBOX := AABB(KITCHEN_ORIGIN + Vector3(-0.77, 0, -0.62), Vector3(1.54, 1.62, 1.24))

const GRASS := Color("#899154")
const EARTH := Color("#a15c43")
const PATH := Color("#d2ad77")
const BAMBOO := Color("#ba854d")
const DARK_WOOD := Color("#694931")
const RICE := Color("#a8ae53")
const STONE := Color("#938574")
const REGIONS := [Vector3(-3.2, 0.21, 2.4), Vector3(2.65, 0.21, 2.3), Vector3(3.2, 0.21, -2.2), HTX_ORIGIN, KITCHEN_ORIGIN]
const POND_HITBOX := AABB(Vector3(0.48, 0.04, 0.71), Vector3(4.34, 0.48, 3.18))
const GARDEN_HITBOX := AABB(Vector3(-5.51, 0.14, 0.66), Vector3(4.20, 0.57, 3.25))
const TITLES := ["Vườn", "Ao", "Chuồng", "HTX", "Bếp Củi"]
const DESCRIPTIONS := ["Ruộng lúa", "Ao sen", "Chuồng Gà Ri", "Hợp tác xã", "Bếp Củi"]
const CAMERA_OFFSET := Vector3(10.0, 10.0, 13.5)

var camera: Camera3D
var marker: MeshInstance3D
var region_label: Label
var tabs: Array[Button] = []
var meshes: Dictionary[String, Mesh] = {}
var batches: Dictionary[String, Array] = {}

func _ready() -> void:
	_make_meshes()
	_make_lighting()
	_make_farm()
	_flush_batches()
	_make_hud()
	_select_region(0)
	get_viewport().size_changed.connect(_fit_camera)
	_fit_camera()

func _exit_tree() -> void:
	get_viewport().size_changed.disconnect(_fit_camera)

func _make_meshes() -> void:
	var box := BoxMesh.new()
	box.size = Vector3.ONE
	meshes["box"] = box
	var prism := CylinderMesh.new()
	prism.radial_segments = 16
	prism.rings = 0
	prism.top_radius = 0.5
	prism.bottom_radius = 0.5
	prism.height = 1.0
	meshes["prism"] = prism
	var edge := prism.duplicate() as CylinderMesh
	edge.radial_segments = 24
	edge.bottom_radius = 0.485
	meshes["edge"] = edge
	var cone := prism.duplicate() as CylinderMesh
	cone.top_radius = 0.0
	cone.radial_segments = 8
	meshes["cone"] = cone
	meshes["facets"] = _faceted_ball(12, 7)
	meshes["detail"] = _faceted_ball(8, 4)
	var ring := TorusMesh.new()
	ring.inner_radius = 0.488
	ring.outer_radius = 0.50
	ring.rings = 32
	ring.ring_segments = 8
	marker = MeshInstance3D.new()
	marker.mesh = ring
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color("#fff1cc")
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	marker.material_override = paint
	marker.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(marker)

func _faceted_ball(segments: int, rings: int) -> ArrayMesh:
	var raw := SphereMesh.new()
	raw.radius = 0.5
	raw.height = 1.0
	raw.radial_segments = segments
	raw.rings = rings
	var source := raw.get_mesh_arrays()
	var vertices: PackedVector3Array = source[Mesh.ARRAY_VERTEX]
	var indices: PackedInt32Array = source[Mesh.ARRAY_INDEX]
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	surface.set_smooth_group(-1)
	for index in indices:
		surface.add_vertex(vertices[index])
	surface.generate_normals()
	return surface.commit()

func _piece(shape: String, point: Vector3, dimensions: Vector3, color: Color, tilt := Vector3.ZERO) -> void:
	var key := "%s:%s" % [shape, color.to_html(false)]
	if not batches.has(key):
		batches[key] = []
	var pose := Transform3D(Basis.from_euler(tilt).scaled_local(dimensions), point)
	batches[key].append(pose)

func _flush_batches() -> void:
	for key in batches:
		var multimesh := MultiMesh.new()
		multimesh.transform_format = MultiMesh.TRANSFORM_3D
		multimesh.mesh = meshes[key.get_slice(":", 0)]
		var poses: Array = batches[key]
		multimesh.instance_count = poses.size()
		for index in poses.size():
			multimesh.set_instance_transform(index, poses[index])
		var group := MultiMeshInstance3D.new()
		group.multimesh = multimesh
		var paint := StandardMaterial3D.new()
		paint.albedo_color = Color.html(key.get_slice(":", 1))
		paint.roughness = 0.92
		group.material_override = paint
		add_child(group)
	batches.clear()

func _make_lighting() -> void:
	camera = Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	add_child(camera)
	camera.position = CAMERA_OFFSET
	camera.look_at(Vector3(0.0, 0.3, 0.0))
	var sky := WorldEnvironment.new()
	sky.environment = Environment.new()
	sky.environment.background_mode = Environment.BG_COLOR
	sky.environment.background_color = Color("#e9d5b4")
	sky.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	sky.environment.ambient_light_color = Color("#f4e9d7")
	sky.environment.ambient_light_energy = 0.48
	add_child(sky)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-55.0, -36.0, 0.0)
	sun.light_color = Color("#ffe9c4")
	sun.light_energy = 0.58
	sun.shadow_enabled = true
	add_child(sun)

func _fit_camera() -> void:
	var viewport := get_viewport().get_visible_rect().size
	var height := maxf(viewport.y, 1.0)
	var aspect := maxf(viewport.x / height, 0.01)
	# A shallow window reserves more vertical room for the unscaled HUD.
	camera.size = maxf(lerpf(12.3, 13.8, 1.0 - smoothstep(390.0, 540.0, viewport.y)), 18.8 / aspect)
	camera.v_offset = 0.0
	var front := camera.unproject_position(Vector3(MAP_SIDE * 0.5, -1.02, MAP_SIDE * 0.5))
	# Fit the visible front corner above the tab bar.
	camera.v_offset = minf(0.0, (viewport.y - 74.0 - front.y) * camera.size / height)

func _make_farm() -> void:
	_piece("box", Vector3(0, -0.96, 0), Vector3(MAP_SIDE, 0.12, MAP_SIDE), EARTH.darkened(0.22))
	_piece("box", Vector3(0, -0.43, 0), Vector3(MAP_SIDE, 0.94, MAP_SIDE), EARTH)
	_piece("box", Vector3(0, 0.088, 0), Vector3(MAP_SIDE, 0.104, MAP_SIDE), GRASS)
	_piece("box", Vector3(0, 0.145, 0.1), Vector3(1.65, 0.02, 9.7), PATH)
	_piece("box", Vector3(0, 0.15, -0.82), Vector3(10.65, 0.028, 1.3), PATH)
	_house(Vector3(-2.65, 0.14, -2.8), false)
	_house(COOP_ORIGIN, true)
	_htx_stall()
	_kitchen_stall()
	_clay_jar(Vector3(-3.94, 0.14, -1.47), 1.0)
	_clay_jar(Vector3(-4.24, 0.14, -1.25), 0.72)
	for field_x in [-4.5, -2.32]:
		_rice_plot(Vector3(field_x, 0.14, 2.28), field_x < -3.0)
	_pond()
	_tree(Vector3(-5.2, 0.13, -2.1), 1.25)
	_tree(Vector3(-4.2, 0.13, -4.45), 0.88)
	_tree(Vector3(1.1, 0.13, -4.45), 1.02)
	_tree(Vector3(5.3, 0.13, -2.8), 0.92)
	for index in 6:
		var x := 1.74 + index * 0.65
		_piece("prism", Vector3(x, 0.46, -1.21), Vector3(0.12, 0.63, 0.12), BAMBOO)
	_piece("box", Vector3(3.37, 0.48, -1.21), Vector3(3.3, 0.09, 0.075), BAMBOO)
	_piece("box", Vector3(3.37, 0.66, -1.21), Vector3(3.3, 0.09, 0.075), BAMBOO)
	_hen(Vector3(2.31, 0.14, -1.75), Color("#b9713e"))
	_hen(Vector3(3.75, 0.14, -1.80), Color("#e8b976"))
	for index in 5:
		var x := -5.48 + index * 0.60
		var z := -0.34 + (index % 2) * 0.28
		_piece("detail", Vector3(x, 0.16, z), Vector3(0.27, 0.11, 0.22), STONE, Vector3(0, index * 0.76, 0))
	for at in [Vector3(-5.56, 0.14, 1.4), Vector3(-1.72, 0.14, 3.99), Vector3(3.9, 0.14, -0.2), Vector3(5.34, 0.14, -0.4), Vector3(0.91, 0.14, -4.01), Vector3(-3.1, 0.14, 4.22), Vector3(2.15, 0.14, 4.62)]:
		_leaves(at)
	_farmer(Vector3(-0.25, 0.15, 1.22))

func _house(origin: Vector3, coop: bool) -> void:
	var scale_factor := 0.72 if coop else 1.0
	var wall := Color("#e8ca91") if not coop else Color("#af7f45")
	var roof := Color("#ae573d") if not coop else Color("#c38449")
	_piece("box", origin + Vector3(0, 0.73, 0) * scale_factor, Vector3(2.7, 1.46, 1.95) * scale_factor, wall)
	for side in [-1, 1]:
		_piece("box", origin + Vector3(0, 1.72, side * 0.57) * scale_factor, Vector3(3.16, 0.17, 1.38) * scale_factor, roof, Vector3(side * 0.48, 0, 0))
		for index in 9:
			var x := (index - 4) * 0.34
			_piece("prism", origin + Vector3(x, 1.805, side * 0.56) * scale_factor, Vector3(0.065, 1.33, 0.065) * scale_factor, roof.lightened(0.035 * (index % 3)), Vector3(PI / 2 + side * 0.48, 0, 0))
		_piece("box", origin + Vector3(0, 1.46, side * 1.16) * scale_factor, Vector3(3.18, 0.14, 0.10) * scale_factor, roof.darkened(0.2))
	_piece("prism", origin + Vector3(0, 2.03, 0) * scale_factor, Vector3(0.14, 3.18, 0.14) * scale_factor, roof.darkened(0.17), Vector3(0, 0, PI / 2))
	_piece("box", origin + Vector3(0, 0.52, 0.98) * scale_factor, Vector3(0.72, 1.08, 0.075) * scale_factor, DARK_WOOD)
	for x in [-0.87, 0.87]:
		_piece("box", origin + Vector3(x, 0.88, 0.983) * scale_factor, Vector3(0.49, 0.51, 0.07) * scale_factor, BAMBOO)
		_piece("box", origin + Vector3(x, 0.88, 0.99) * scale_factor, Vector3(0.39, 0.42, 0.08) * scale_factor, DARK_WOOD)
	_piece("box", origin + Vector3(0, 0.07, 1.08) * scale_factor, Vector3(2.84, 0.14, 0.44) * scale_factor, roof)

func _htx_stall() -> void:
	_piece("box", HTX_ORIGIN + Vector3.UP * 0.06, Vector3(1.36, 0.12, 1.14), EARTH)
	for x in [-0.56, 0.56]:
		for z in [-0.43, 0.43]:
			_piece("box", HTX_ORIGIN + Vector3(x, 0.65, z), Vector3(0.09, 1.18, 0.09), DARK_WOOD)
	_piece("box", HTX_ORIGIN + Vector3(0, 0.60, 0.29), Vector3(1.25, 0.14, 0.41), BAMBOO)
	_piece("box", HTX_ORIGIN + Vector3(0, 1.26, 0), Vector3(1.49, 0.13, 1.22),
		Color("#ae573d"), Vector3(0.18, 0, 0))
	_piece("box", HTX_ORIGIN + Vector3(0, 1.13, 0.57), Vector3(1.41, 0.18, 0.08), DARK_WOOD)
	var sign := Label3D.new()
	sign.text = "HTX"
	sign.font_size = 28
	sign.pixel_size = 0.006
	sign.modulate = Color("#fff0d1")
	sign.outline_size = 0
	sign.position = HTX_ORIGIN + Vector3(0, 1.135, 0.62)
	add_child(sign)

func _kitchen_stall() -> void:
	var at := KITCHEN_ORIGIN
	var clay := Color("#985b42")
	_piece("box", at + Vector3.UP * 0.08, Vector3(1.49, 0.15, 1.2), EARTH)
	_piece("box", at + Vector3(0, 0.55, -0.35), Vector3(1.42, 1.08, 0.13), BAMBOO.darkened(0.16))
	for x in [-0.63, 0.63]:
		_piece("box", at + Vector3(x, 0.58, 0.43), Vector3(0.10, 1.18, 0.10), DARK_WOOD)
	_piece("box", at + Vector3(0, 1.18, 0.03), Vector3(1.61, 0.15, 1.27), clay, Vector3(0.16, 0, 0))
	_piece("box", at + Vector3(0.43, 1.39, -0.31), Vector3(0.26, 0.58, 0.25), clay.darkened(0.20))
	_piece("prism", at + Vector3(0, 0.32, 0.21), Vector3(0.95, 0.48, 0.66), clay)
	_piece("facets", at + Vector3(0, 0.65, 0.21), Vector3(0.49, 0.32, 0.49), DARK_WOOD)

func _clay_jar(origin: Vector3, amount: float) -> void:
	var clay := Color("#ae633f")
	_piece("facets", origin + Vector3.UP * 0.21 * amount, Vector3(0.40, 0.43, 0.40) * amount, clay)
	_piece("prism", origin + Vector3.UP * 0.415 * amount, Vector3(0.23, 0.10, 0.23) * amount, clay.lightened(0.08))
	_piece("prism", origin + Vector3.UP * 0.467 * amount, Vector3(0.161, 0.009, 0.161) * amount, DARK_WOOD)

func _leaves(origin: Vector3) -> void:
	for index in range(3):
		var yaw := index * TAU / 3.0
		var point := origin + Vector3(cos(yaw) * 0.10, 0.20, sin(yaw) * 0.10)
		_piece("cone", point, Vector3(0.12, 0.43, 0.09), GRASS.darkened(0.30),
			Vector3(0.0, -yaw, -0.47))

func _rice_plot(origin: Vector3, mature: bool) -> void:
	_piece("box", origin + Vector3.UP * 0.045, Vector3(1.98, 0.09, 3.25), EARTH.darkened(0.21))
	var leaf := RICE.darkened(0.13) if mature else GRASS.darkened(0.28)
	for x in 4:
		for z in 7:
			var root := origin + Vector3((x - 1.5) * 0.43, 0.1, (z - 3) * 0.43)
			for angle in [-0.46, 0.10, 0.45]:
				var length: float = (0.57 if mature else 0.40) - absf(angle) * 0.15
				_piece("cone", root + Vector3(angle * 0.26, 0.18, 0), Vector3(0.12, length, 0.09),
					leaf, Vector3(0, 0, -angle))
			if mature:
				_piece("detail", root + Vector3(0.055, 0.42, 0.015), Vector3(0.10, 0.23, 0.09),
					Color("#e6bf58"), Vector3(0, 0, -0.36))
				_piece("detail", root + Vector3(-0.055, 0.35, -0.04), Vector3(0.079, 0.16, 0.08),
					Color("#d7a94e"), Vector3(0, 0, 0.45))

func _pond() -> void:
	var center := REGIONS[1] - Vector3.UP * 0.06
	_piece("edge", center, Vector3(4.52, 0.17, 3.42), Color("#bc9a66"))
	_piece("edge", center + Vector3.UP * 0.085, Vector3(4.25, 0.04, 3.21), Color("#50897e"))
	_piece("edge", center + Vector3.UP * 0.107, Vector3(3.70, 0.005, 2.67), Color("#37796e"))
	for index in 16:
		var angle := (index + 0.35) * TAU / 16.0
		var point := center + Vector3(cos(angle) * 2.02, 0.11, sin(angle) * 1.47)
		var scale_factor := 0.86 + (index % 4) * 0.09
		_piece("facets", point, Vector3(0.44, 0.35, 0.44) * scale_factor,
			STONE.lightened((index % 3) * 0.07), Vector3(0.16, angle, 0.20))
	for offset in [Vector3(0.45, 0.13, -0.78), Vector3(0.72, 0.13, -0.32), Vector3(1.13, 0.13, -0.63), Vector3(-1.02, 0.13, 0.38)]:
		_piece("prism", center + offset, Vector3(0.52, 0.028, 0.43), Color("#849851"))
		for petal in 5:
			var angle := petal * TAU / 5.0
			_piece("detail", center + offset + Vector3(cos(angle) * 0.082, 0.09, sin(angle) * 0.082),
				Vector3(0.09, 0.12, 0.16), Color("#d68794"), Vector3(0.4, angle, 0))
		_piece("detail", center + offset + Vector3.UP * 0.11, Vector3(0.11, 0.11, 0.11), Color("#e5bc74"))
	for index in 5:
		var step := center + Vector3(-2.20 + index * 0.18, 0.17, -0.64)
		_piece("box", step, Vector3(0.165, 0.10, 0.75), BAMBOO.lightened((index % 3) * 0.06))
	for z in [-0.91, -0.37]:
		_piece("prism", center + Vector3(-1.51, 0.11, z), Vector3(0.12, 0.22, 0.12), DARK_WOOD)
	for offset in [Vector3(-0.18, 0.125, 0.22), Vector3(0.25, 0.125, 0.64)]:
		_piece("detail", center + offset, Vector3(0.34, 0.04, 0.13), Color("#c78b52"), Vector3(0, -0.64, 0))
		_piece("cone", center + offset + Vector3(-0.16, 0, -0.13), Vector3(0.10, 0.16, 0.038),
			Color("#b77847"), Vector3(0.53, 0.43, -PI / 2))

func _tree(origin: Vector3, amount: float) -> void:
	_piece("prism", origin + Vector3.UP * 0.63 * amount, Vector3(0.31, 1.28, 0.31) * amount, DARK_WOOD)
	for index in 6:
		var angle := index * TAU / 6.0
		var point := origin + Vector3(cos(angle) * 0.49, 1.43 + (index % 3) * 0.17, sin(angle) * 0.46) * amount
		var width := 1.18 + (index % 2) * 0.19
		_piece("facets", point, Vector3(width, 1.18, width * 0.92) * amount,
			Color("#657948").lightened(index * 0.037), Vector3(0.12, angle, 0.17))
	_piece("facets", origin + Vector3(0.10, 2.15, -0.04) * amount,
		Vector3(1.22, 0.85, 1.14) * amount, Color("#869451"))

func _hen(origin: Vector3, feathers: Color) -> void:
	_piece("facets", origin + Vector3(0, 0.30, 0), Vector3(0.63, 0.48, 0.45), feathers)
	_piece("facets", origin + Vector3(0.26, 0.54, 0), Vector3(0.28, 0.27, 0.27), feathers.lightened(0.10))
	_piece("detail", origin + Vector3(0.24, 0.69, 0), Vector3(0.16, 0.12, 0.10), Color("#ae573d"))
	_piece("detail", origin + Vector3(0.35, 0.47, 0.025), Vector3(0.09, 0.11, 0.074), Color("#ae573d"))
	_piece("cone", origin + Vector3(0.405, 0.54, 0), Vector3(0.085, 0.14, 0.084),
		Color("#d29b52"), Vector3(0, 0, -PI / 2))
	for side in [-1, 1]:
		_piece("detail", origin + Vector3(-0.08, 0.36, side * 0.18), Vector3(0.36, 0.22, 0.13),
			feathers.lightened(0.15), Vector3(0, side * 0.15, -0.24))
		_piece("detail", origin + Vector3(-0.32, 0.48, side * 0.08), Vector3(0.16, 0.32, 0.13),
			feathers.darkened(0.17), Vector3(side * 0.21, 0, 0.59))
		_piece("detail", origin + Vector3(0.30, 0.57, side * 0.122), Vector3(0.047, 0.048, 0.035), DARK_WOOD.darkened(0.30))
		_piece("prism", origin + Vector3(0.025, 0.09, side * 0.12), Vector3(0.047, 0.18, 0.047), BAMBOO)

func _farmer(origin: Vector3) -> void:
	var shirt := Color("#a55340")
	var skin := Color("#dfab76")
	for x in [-0.12, 0.12]:
		_piece("prism", origin + Vector3(x, 0.22, 0), Vector3(0.17, 0.42, 0.19), DARK_WOOD)
		_piece("facets", origin + Vector3(x * 2.3, 0.49, 0.02), Vector3(0.18, 0.3, 0.18), shirt)
	_piece("facets", origin + Vector3.UP * 0.53, Vector3(0.52, 0.52, 0.35), shirt)
	_piece("facets", origin + Vector3.UP * 0.91, Vector3(0.44, 0.42, 0.43), skin)
	_piece("cone", origin + Vector3.UP * 1.16, Vector3(0.72, 0.34, 0.72), Color("#e6c184"), Vector3(-0.12, 0, 0.1))

func _make_hud() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	var bar := HBoxContainer.new()
	bar.name = "RegionTabs"
	bar.add_theme_constant_override("separation", 8)
	layer.add_child(bar)
	bar.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	bar.grow_horizontal = Control.GROW_DIRECTION_BOTH
	bar.grow_vertical = Control.GROW_DIRECTION_BEGIN
	bar.offset_top = -64
	bar.offset_bottom = -12
	var group := ButtonGroup.new()
	for index in TITLES.size():
		var tab := _dock_button(TITLES[index])
		tab.toggle_mode = true
		tab.button_group = group
		tab.pressed.connect(_pick_region.bind(index))
		bar.add_child(tab)
		tabs.append(tab)
	if show_inventory:
		inventory_button = _dock_button("Kho")
		inventory_button.pressed.connect(func() -> void: inventory_requested.emit())
		bar.add_child(inventory_button)
		work_button = _dock_button("Việc")
		work_button.pressed.connect(func() -> void: work_requested.emit())
		bar.add_child(work_button)
	var badge := PanelContainer.new()
	badge.name = "RegionLabel"
	badge.add_theme_stylebox_override("panel", _rounded(Color("#f4e5c2")))
	layer.add_child(badge)
	badge.position = Vector2(18, 14)
	region_label = Label.new()
	region_label.add_theme_color_override("font_color", Color("#3f3425"))
	region_label.add_theme_font_size_override("font_size", 17)
	badge.add_child(region_label)

func _dock_button(text: String) -> Button:
	var control := Button.new()
	control.text = text
	control.custom_minimum_size = Vector2(88, 48)
	control.add_theme_font_size_override("font_size", 17)
	control.add_theme_color_override("font_color", Color("#3f3425"))
	control.add_theme_color_override("font_hover_color", Color("#3f3425"))
	control.add_theme_color_override("font_pressed_color", Color("#fff2cd"))
	control.add_theme_color_override("font_focus_color", Color("#3f3425"))
	control.add_theme_stylebox_override("normal", _rounded(Color("#f4e5c2")))
	control.add_theme_stylebox_override("hover", _rounded(Color("#fff0d0")))
	control.add_theme_stylebox_override("pressed", _rounded(Color("#486544")))
	return control

func _rounded(color: Color) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = color
	style.set_corner_radius_all(13)
	style.content_margin_left = 16
	style.content_margin_right = 16
	style.content_margin_top = 8
	style.content_margin_bottom = 8
	return style

func _unhandled_input(event: InputEvent) -> void:
	if not event is InputEventMouseButton or event.button_index != MOUSE_BUTTON_LEFT or event.pressed:
		return
	var ray_origin := camera.project_ray_origin(event.position)
	var direction := camera.project_ray_normal(event.position)
	if KITCHEN_HITBOX.intersects_ray(ray_origin, direction) != null:
		_pick_region(4)
	elif HTX_HITBOX.intersects_ray(ray_origin, direction) != null:
		_pick_region(3)
	elif COOP_HITBOX.intersects_ray(ray_origin, direction) != null:
		_pick_region(2)
	elif POND_HITBOX.intersects_ray(ray_origin, direction) != null:
		_pick_region(1)
	elif GARDEN_HITBOX.intersects_ray(ray_origin, direction) != null:
		_pick_region(0)
	else:
		return
	get_viewport().set_input_as_handled()

func _pick_region(index: int) -> void:
	_select_region(index)
	room_requested.emit(index)

func _select_region(index: int) -> void:
	for slot in tabs.size():
		tabs[slot].set_pressed_no_signal(slot == index)
	region_label.text = DESCRIPTIONS[index]
	marker.position = REGIONS[index] + Vector3(0, 0.32, 0)
	var region_scale := [Vector3(4.85, 1.0, 3.84), Vector3(4.45, 1.0, 3.4), Vector3(4.1, 1.0, 3.35), Vector3(1.85, 1.0, 1.65), Vector3(1.92, 1.0, 1.70)]
	marker.scale = region_scale[index]
