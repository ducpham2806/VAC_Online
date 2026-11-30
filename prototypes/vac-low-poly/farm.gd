extends Node3D
## A visual-only scene. Geometry uses local art units and has no game state.

const GRASS := Color("#789b48")
const EARTH := Color("#a96143")
const PATH := Color("#d9af72")
const BAMBOO := Color("#bb894b")
const DARK_WOOD := Color("#694931")
const RICE := Color("#b0bf50")
const STONE := Color("#9a9479")
const REGIONS := [Vector3(-3.2, 0.21, 2.4), Vector3(2.65, 0.21, 2.3), Vector3(3.2, 0.21, -2.2)]
const TITLES := ["Vườn", "Ao", "Chuồng"]
const DESCRIPTIONS := ["Ruộng lúa", "Ao sen", "Chuồng Gà Ri"]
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

func _make_meshes() -> void:
	var box := BoxMesh.new()
	box.size = Vector3.ONE
	meshes["box"] = box
	var prism := CylinderMesh.new()
	prism.radial_segments = 8
	prism.rings = 0
	prism.top_radius = 0.5
	prism.bottom_radius = 0.5
	prism.height = 1.0
	meshes["prism"] = prism
	var cone := prism.duplicate() as CylinderMesh
	cone.top_radius = 0.0
	meshes["cone"] = cone
	meshes["facets"] = _make_rock()
	var ring := TorusMesh.new()
	ring.inner_radius = 0.48
	ring.outer_radius = 0.50
	ring.rings = 32
	ring.ring_segments = 8
	marker = MeshInstance3D.new()
	marker.mesh = ring
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color("#fff4be")
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	marker.material_override = paint
	marker.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(marker)

func _make_rock() -> ArrayMesh:
	var raw := SphereMesh.new()
	raw.radius = 0.5
	raw.height = 1.0
	raw.radial_segments = 7
	raw.rings = 3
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
	sky.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	sky.environment.ambient_light_color = Color("#dce8e4")
	sky.environment.ambient_light_energy = 0.46
	add_child(sky)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-55.0, -36.0, 0.0)
	sun.light_color = Color("#fff0d2")
	sun.light_energy = 0.58
	sun.shadow_enabled = true
	add_child(sun)

func _fit_camera() -> void:
	var viewport := get_viewport().get_visible_rect().size
	var aspect := viewport.x / maxf(viewport.y, 1.0)
	# A shallow window reserves more vertical room for the unscaled HUD.
	camera.size = maxf(lerpf(11.2, 12.8, 1.0 - smoothstep(390.0, 540.0, viewport.y)), 16.5 / aspect)

func _make_farm() -> void:
	var base_turn := Vector3(0, PI / 8, 0)
	_piece("prism", Vector3(0, -0.46, 0), Vector3(15.1, 1.0, 12.0), EARTH, base_turn)
	_piece("prism", Vector3(0, 0.03, 0), Vector3(15.15, 0.21, 12.05), GRASS, base_turn)
	_piece("box", Vector3(0, 0.145, 0.1), Vector3(1.65, 0.02, 9.7), PATH)
	_piece("box", Vector3(0, 0.15, -0.82), Vector3(10.65, 0.028, 1.3), PATH)
	_house(Vector3(-2.65, 0.14, -2.8), false)
	_house(Vector3(3.15, 0.14, -2.97), true)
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
	for offset in [Vector3(2.08, 0.14, -1.7), Vector3(4.1, 0.14, -1.96), Vector3(3.5, 0.14, -1.76)]:
		_hen(offset)
	_farmer(Vector3(-0.25, 0.15, 1.22))

func _house(origin: Vector3, coop: bool) -> void:
	var scale_factor := 0.72 if coop else 1.0
	var wall := Color("#e8ca91") if not coop else Color("#af7f45")
	var roof := Color("#b8563c") if not coop else Color("#d9a04b")
	_piece("box", origin + Vector3(0, 0.73, 0) * scale_factor, Vector3(2.7, 1.46, 1.95) * scale_factor, wall)
	for side in [-1, 1]:
		_piece("box", origin + Vector3(0, 1.72, side * 0.57) * scale_factor, Vector3(3.16, 0.17, 1.38) * scale_factor, roof, Vector3(side * 0.48, 0, 0))
		for index in 9:
			var x := (index - 4) * 0.34
			_piece("prism", origin + Vector3(x, 1.805, side * 0.56) * scale_factor, Vector3(0.065, 1.33, 0.065) * scale_factor, roof.darkened(0.12), Vector3(PI / 2 + side * 0.48, 0, 0))
	_piece("prism", origin + Vector3(0, 2.03, 0) * scale_factor, Vector3(0.14, 3.18, 0.14) * scale_factor, roof.darkened(0.17), Vector3(0, 0, PI / 2))
	_piece("box", origin + Vector3(0, 0.52, 0.98) * scale_factor, Vector3(0.72, 1.08, 0.075) * scale_factor, DARK_WOOD)
	for x in [-0.87, 0.87]:
		_piece("box", origin + Vector3(x, 0.88, 0.99) * scale_factor, Vector3(0.39, 0.42, 0.08) * scale_factor, DARK_WOOD)
	_piece("box", origin + Vector3(0, 0.07, 1.08) * scale_factor, Vector3(2.84, 0.14, 0.44) * scale_factor, roof)

func _rice_plot(origin: Vector3, mature: bool) -> void:
	_piece("box", origin + Vector3.UP * 0.045, Vector3(1.98, 0.09, 3.25), EARTH.darkened(0.21))
	for x in 4:
		for z in 7:
			var root := origin + Vector3((x - 1.5) * 0.43, 0.1, (z - 3) * 0.43)
			for angle in [-0.27, 0.24]:
				_piece("cone", root + Vector3(angle * 0.34, 0.19, 0), Vector3(0.16, 0.42, 0.16), RICE if mature else GRASS.lightened(0.17), Vector3(0, 0, -angle))
			if mature:
				_piece("facets", root + Vector3(0.04, 0.38, 0), Vector3(0.10, 0.22, 0.10), Color("#dfb84b"), Vector3(0, 0, -0.32))

func _pond() -> void:
	var center := REGIONS[1] - Vector3.UP * 0.06
	_piece("prism", center, Vector3(4.52, 0.14, 3.42), STONE)
	_piece("prism", center + Vector3.UP * 0.075, Vector3(4.25, 0.06, 3.21), Color("#448d84"))
	for index in 14:
		var angle := (index + 0.35) * TAU / 14.0
		var point := center + Vector3(cos(angle) * 2.02, 0.11, sin(angle) * 1.47)
		_piece("facets", point, Vector3(0.46, 0.36, 0.47), STONE, Vector3(0, angle, 0))
	for offset in [Vector3(0.4, 0.14, -0.78), Vector3(0.72, 0.14, -0.42), Vector3(1.07, 0.14, -0.84), Vector3(-1.17, 0.14, 0.33)]:
		_piece("prism", center + offset, Vector3(0.49, 0.024, 0.39), GRASS.lightened(0.14))
		_piece("facets", center + offset + Vector3.UP * 0.075, Vector3(0.22, 0.16, 0.22), Color("#d9879d"))
	for index in 5:
		_piece("box", center + Vector3(-2.2 + index * 0.18, 0.17, -0.64), Vector3(0.165, 0.10, 0.75), BAMBOO)

func _tree(origin: Vector3, amount: float) -> void:
	_piece("prism", origin + Vector3.UP * 0.63 * amount, Vector3(0.31, 1.28, 0.31) * amount, DARK_WOOD)
	for index in 4:
		var angle := index * TAU / 4.0
		var point := origin + Vector3(cos(angle) * 0.46, 1.4 + (index % 2) * 0.32, sin(angle) * 0.51) * amount
		_piece("facets", point, Vector3(1.42, 1.48, 1.35) * amount, GRASS.darkened(index * 0.055), Vector3(0, angle, 0))

func _hen(origin: Vector3) -> void:
	var feathers := Color("#e8b961")
	_piece("facets", origin + Vector3(0, 0.29, 0), Vector3(0.46, 0.39, 0.33), feathers)
	_piece("facets", origin + Vector3(0.19, 0.47, 0), Vector3(0.23, 0.25, 0.23), feathers.lightened(0.12))
	_piece("facets", origin + Vector3(0.18, 0.61, 0), Vector3(0.105, 0.11, 0.10), Color("#b8563c"))
	_piece("facets", origin + Vector3(0.30, 0.45, 0), Vector3(0.14, 0.08, 0.105), Color("#bf7d3c"))
	_piece("cone", origin + Vector3(-0.20, 0.37, 0), Vector3(0.20, 0.27, 0.22), feathers, Vector3(0, 0, 0.8))
	for z in [-0.08, 0.08]:
		_piece("prism", origin + Vector3(0, 0.08, z), Vector3(0.047, 0.16, 0.047), BAMBOO)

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
		var tab := Button.new()
		tab.text = TITLES[index]
		tab.custom_minimum_size = Vector2(88, 48)
		tab.toggle_mode = true
		tab.button_group = group
		tab.add_theme_font_size_override("font_size", 17)
		tab.add_theme_color_override("font_color", Color("#3f3425"))
		tab.add_theme_color_override("font_hover_color", Color("#3f3425"))
		tab.add_theme_color_override("font_pressed_color", Color("#fff2cd"))
		tab.add_theme_color_override("font_focus_color", Color("#3f3425"))
		tab.add_theme_stylebox_override("normal", _rounded(Color("#f4e5c2")))
		tab.add_theme_stylebox_override("hover", _rounded(Color("#fff0d0")))
		tab.add_theme_stylebox_override("pressed", _rounded(Color("#486544")))
		tab.pressed.connect(_select_region.bind(index))
		bar.add_child(tab)
		tabs.append(tab)
	var badge := PanelContainer.new()
	badge.name = "RegionLabel"
	badge.add_theme_stylebox_override("panel", _rounded(Color("#f4e5c2")))
	layer.add_child(badge)
	badge.position = Vector2(18, 14)
	region_label = Label.new()
	region_label.add_theme_color_override("font_color", Color("#3f3425"))
	region_label.add_theme_font_size_override("font_size", 17)
	badge.add_child(region_label)

func _rounded(color: Color) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = color
	style.set_corner_radius_all(13)
	style.content_margin_left = 16
	style.content_margin_right = 16
	style.content_margin_top = 8
	style.content_margin_bottom = 8
	return style

func _select_region(index: int) -> void:
	tabs[index].set_pressed_no_signal(true)
	region_label.text = DESCRIPTIONS[index]
	marker.position = REGIONS[index] + Vector3(0, 0.32, 0)
	var region_scale := [Vector3(4.85, 1.0, 3.84), Vector3(4.45, 1.0, 3.4), Vector3(4.1, 1.0, 3.35)]
	marker.scale = region_scale[index]
