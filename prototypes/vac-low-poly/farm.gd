extends Node3D
## Farm overview. Geometry uses local art units.

signal room_requested(index: int)
signal inventory_requested
signal work_requested
signal job_requested(job: String)

const CELL := Vector3(1.39,0.105,1.62)
var life
var soil_paints := {}
var water := ShaderMaterial.new()
var crown_groups: Array[Node3D] = []

func plot_position(plot: Dictionary) -> Vector3:
	# New western strips extend outwards, preserving every existing position.
	var col := int(plot.x)
	var x := col if col < 3 else 2 - col
	return Vector3(-5.49 + (x + 0.5) * CELL.x, 0.20, 0.68 + (int(plot.z) + 0.5) * CELL.z)


var show_inventory := false
var inventory_button: Button
var work_button: Button

const Details := preload("./integration/VillageDetail.gd")
const MAP_SIDE := 12.8
const COOP_ORIGIN := Vector3(3.15, 0.14, -2.97)
const COOP_HITBOX := AABB(COOP_ORIGIN + Vector3(-1.18, 0, -0.87), Vector3(2.36, 1.59, 1.82))

const HTX_ORIGIN := Vector3(5.14, 0.14, -0.03)
const HTX_HITBOX := AABB(HTX_ORIGIN + Vector3(-0.71, 0, -0.59), Vector3(1.42, 1.63, 1.18))

const KITCHEN_ORIGIN := Vector3(-5.02, 0.14, -0.62)
const KITCHEN_HITBOX := AABB(KITCHEN_ORIGIN + Vector3(-0.77, 0, -0.62), Vector3(1.54, 1.62, 1.24))

const GRASS := Color("#73ba45")
const EARTH := Color("#ac6439")
const PATH := Color("#d7a55e")
const BAMBOO := Color("#ba854d")
const DARK_WOOD := Color("#694931")
const RICE := Color("#a8ae53")
const STONE := Color("#a69681")
const REGIONS := [Vector3(-3.2, 0.21, 2.4), Vector3(2.65, 0.21, 2.3), Vector3(3.2, 0.21, -2.2), HTX_ORIGIN, KITCHEN_ORIGIN]
const POND_HITBOX := AABB(Vector3(0.48, 0.04, 0.71), Vector3(4.34, 0.48, 3.18))
const GARDEN_HITBOX := AABB(Vector3(-5.51, 0.14, 0.66), Vector3(4.20, 0.57, 3.25))
const TITLES := ["Vườn", "Ao", "Chuồng", "HTX", "Bếp Củi"]
const DESCRIPTIONS := ["Ruộng lúa", "Ao sen", "Chuồng Gà Ri", "Hợp tác xã", "Bếp Củi"]
const CAMERA_OFFSET := Vector3(6.2, 12.6, 15.5)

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
	if show_inventory:
		life = load("res://farm/integration/FieldLife.gd").new()
		life.crowns = crown_groups
		add_child(life)
	_select_region(0)
	get_viewport().size_changed.connect(_fit_camera)
	_fit_camera()

func _exit_tree() -> void:
	get_viewport().size_changed.disconnect(_fit_camera)

func _make_meshes() -> void:
	var box := BoxMesh.new()
	box.size = Vector3.ONE
	meshes["box"] = box
	meshes["tile"] = _tile_mesh()
	for shape in ["glaze","board","masonry","pane","plaster"]:
		meshes[shape] = meshes["tile"]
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
	meshes["facets"] = SphereMesh.new()
	meshes["facets"].radial_segments = 12
	meshes["facets"].rings = 7
	meshes["foliage"] = meshes["facets"]
	meshes["straw"] = meshes["cone"]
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

func _flush_batches(parent: Node3D = self) -> void:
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
		if paint.albedo_color.to_html(false) == GRASS.to_html(false):
			var meadow := ShaderMaterial.new()
			meadow.shader = preload("./integration/Meadow.gdshader")
			group.material_override = meadow
		elif key in ["edge:199da9","edge:52dadd"]:
			water.shader = preload("./integration/PondWater.gdshader")
			group.material_override = water
		elif Details.FINISHES.has(key.get_slice(":",0)):
			group.material_override = Details.paint(paint.albedo_color,Details.FINISHES[key.get_slice(":",0)])
		else:
			group.material_override = paint
		parent.add_child(group)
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
	sky.environment.ambient_light_color = Color("#fffbf2")
	sky.environment.ambient_light_energy = 0.51
	add_child(sky)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-55.0, -36.0, 0.0)
	sun.light_color = Color("#fff4dc")
	sun.light_energy = 0.47
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 37.0
	sun.shadow_blur = 1.65
	add_child(sun)

var sidebar := 0.0
var resources := Label.new()
var fish: Array[Node3D] = []
var hens: Array[Node3D] = []
var eggs: Array[Node3D] = []
var beds := Node3D.new()
var last_crops: Array = []
var plot_nodes := {}
var leaves
var steam := Node3D.new()
var meal: Node3D
var kitchen_selected := false
const STORE := Vector3(-2.65, 0.14, -2.8)

func set_sidebar(width: float) -> void:
	sidebar = width
	marker.visible = width > 0
	resources.get_parent().offset_right = -16 - sidebar
	resources.get_parent().offset_left = -16 - sidebar - resources.get_parent().get_combined_minimum_size().x
	_fit_camera()

func _fit_camera() -> void:
	if life != null:
		life.fit()
		return
	var viewport := get_viewport().get_visible_rect().size
	var height := maxf(viewport.y, 1)
	if not show_inventory:
		camera.size = maxf(14.7 * height / maxf(height - 84, 1), 18.8 * height / viewport.x)
		camera.v_offset = -1.80
		return
	camera.size = maxf(9.4 * height / maxf(height - 68, 1), 14.9 * height / maxf(viewport.x - sidebar, 1))
	camera.h_offset = sidebar * camera.size / (2 * height)
	camera.v_offset = -0.19

func _attach(scene: PackedScene, at: Vector3, amount: float, parent: Node3D = self) -> Node3D:
	var item := scene.instantiate() as Node3D
	item.position = at
	item.scale = Vector3.ONE * amount
	parent.add_child(item)
	return item

func sync_land(data: Dictionary) -> void:
	resources.text = "%d vàng   •   %d thể lực" % [data.gold, data.stamina]
	for k in mini(data.pond.size(), fish.size()):
		fish[k].visible = data.pond[k].stocked
		fish[k].scale = Vector3.ONE * (0.54 if data.pond[k].mature else 0.37)
	for k in mini(data.coop.size(), hens.size()):
		hens[k].visible = data.coop[k].stocked
		eggs[k].visible = data.coop[k].stocked and data.coop[k].mature
	steam.visible = not kitchen_selected and data.kitchen.state == "cooking"
	meal.visible = not kitchen_selected and data.kitchen.state == "ready"
	soup.visible = meal.visible and data.kitchen.isSoup
	meal.visible = meal.visible and not soup.visible
	life.update(data)
	if last_crops == data.plots:
		return
	# A harvest should not reinstantiate all 28 plots and their GLBs.
	last_crops = data.plots.duplicate(true)
	var remaining := plot_nodes.duplicate()
	for plot in last_crops:
		remaining.erase(plot.id)
		var tile: Node3D = plot_nodes.get(plot.id)
		if tile != null:
			if tile.get_meta("plot") == plot:
				continue
			_remove_plot(plot.id)
		tile = Node3D.new()
		tile.name = plot.id
		tile.set_meta("plot", plot)
		plot_nodes[plot.id] = tile
		beds.add_child(tile)
		var at := plot_position(plot)
		var soil := MeshInstance3D.new()
		soil.mesh = meshes["tile"]
		soil.scale = CELL * 0.945
		soil.position = at
		soil.name = plot.id
		var planted: bool = plot.species != null
		if not soil_paints.has(planted):
			var paint := ShaderMaterial.new()
			paint.shader = preload("./integration/Soil.gdshader")
			paint.set_shader_parameter("planted",planted)
			soil_paints[planted] = paint
		soil.material_override = soil_paints[planted]
		tile.add_child(soil)
		if plot.species:
			_plant(tile, plot, at + Vector3.UP * 0.06, minf(CELL.x,CELL.z))

	for id in remaining:
		_remove_plot(id)

func _remove_plot(id: String) -> void:
	var tile: Node3D = plot_nodes[id]
	beds.remove_child(tile)
	tile.queue_free()
	plot_nodes.erase(id)

var soup: Node3D
func _plant(tile: Node3D, plot: Dictionary, at: Vector3, width: float) -> void:
	if plot.species == "CROP_01":
		var asset := "lua-chin" if plot.mature else "lua-dang-lon"
		_attach(load("res://asset/" + asset + ".glb"), at, width * 0.32, tile)
		return
	var size := width * (1.0 if plot.mature else 0.55)
	for j in 4:
		var pos := at + Vector3((j % 2) - 0.5, 0, floori(j / 2.0) - 0.5) * width * 0.42
		if plot.species in ["CROP_03", "CROP_05"]:
			var corn: bool = plot.species == "CROP_03"
			var model := load("res://art/waxy_corn.glb") if corn else load("res://art/mustard_greens.glb")
			_attach(model, pos, size * (0.43 if corn else 0.61), tile)
		else:
			if leaves == null:
				leaves = load("res://LeafPatch.gd").new()
			var sprout: MeshInstance3D = leaves.plant(plot.species)
			sprout.position = pos
			sprout.rotation.y = j * 1.47
			sprout.scale = Vector3.ONE * size * 0.67
			tile.add_child(sprout)

func _meadow() -> void:
	_piece("box", Vector3(0, 0.088, 0), Vector3(60, 0.104, 60), GRASS)
	var rng := RandomNumberGenerator.new()
	rng.seed = 14122026
	for k in 950:
		var x := rng.randf_range(-14, 14)
		var z := rng.randf_range(-10, 10)
		var at := Vector3(x, 0.14, z)
		if (absf(x) < 5.55 and absf(z) < 4) or (x < -1 and x > -11.3 and z > 0.45 and z < 7.4):
			continue
		if k % 7 == 0:
			_piece("detail", at + Vector3.UP * 0.083, Vector3(0.13,0.1,0.13), Color("#ffe584") if k % 2 else Color("#fff6d9"))
		for side in [-1, 1]:
			_piece("detail", at + Vector3(side * 0.055, 0.045, 0), Vector3(0.065,0.18,0.075), Color("#60b344") if k % 3 else Color("#bddd50"), Vector3(0, x, -side * 0.63))
	for k in 48:
		var x := rng.randf_range(-12, 12)
		var z := rng.randf_range(-9, 9)
		if x > 7.2 or x < -12.1 or z < -6.1 or z > 8.75 or (x < -7 and z < -1.5):
			_tree(Vector3(x, 0.14, z), rng.randf_range(0.65, 1.19))
	for k in 58:
		var z := rng.randf_range(-2.4,8)
		var x := rng.randf_range(-0.49,0.49) + sin(z*0.72)*smoothstep(3,6,z)*1.2
		if k % 2 == 0:
			x = rng.randf_range(-4.8,5.1)
			z = rng.randf_range(-0.96,-0.14)
		_piece("detail",Vector3(x,0.144,z),Vector3(0.15,0.018,0.10),Color("#edbd76") if k%3 else Color("#b78447"))

func _livestock() -> void:
	for x in [2.14, 3.61]:
		var at := Vector3(x, 0.24, -1.35)
		hens.append(_attach(load("res://art/ga_ri_hen.glb"), at, 1.07))
		hens[-1].hide()
		var egg := MeshInstance3D.new()
		egg.mesh = meshes["facets"]
		egg.position = at + Vector3(0.45, 0.14, 0)
		egg.scale = Vector3(0.21, 0.29, 0.21)
		egg.hide()
		add_child(egg)
		eggs.append(egg)
	for k in 3:
		var perch := _attach(load("res://asset/ca-ro-dong.glb"), Vector3(1.54 + k * 1.06, 0.31, 2.18 + sin(k * 3.9) * 0.55), 0.5)
		perch.rotation.y = k * 2.25
		perch.hide()
		fish.append(perch)
	add_child(beds)
	add_child(steam)
	for k in 3:
		var puff := MeshInstance3D.new()
		puff.mesh = meshes["facets"]
		puff.scale = Vector3.ONE * (0.18 + k * 0.075)
		puff.position = KITCHEN_ORIGIN + Vector3(sin(k) * 0.18, 1.68 + k * 0.23, 0)
		steam.add_child(puff)
	steam.hide()
	meal = _attach(load("res://asset/bat-com.glb"), KITCHEN_ORIGIN + Vector3(0.3, 0.27, 0.81), 0.67)
	meal.hide()
	soup = _attach(load("res://art/fish_soup_bowl.glb"), meal.position, 0.67)
	soup.hide()

func _make_farm() -> void:
	_meadow()
	for side in [-1, 1]:
		for k in 10:
			var at := Vector3(side * (1.1 + k * 0.58), 0.14, 7.52 if side < 0 and show_inventory else 4.51)
			_piece("prism", at + Vector3.UP * 0.23, Vector3(0.12, 0.52, 0.12), BAMBOO)
			if k < 9:
				for y in [0.18, 0.35]:
					_piece("board", at + Vector3(side * 0.29, y, 0), Vector3(0.59, 0.066, 0.065), DARK_WOOD)
			if k % 3 == 1:
				_leaves(at + Vector3.BACK * 0.14)
				for j in 4:
					_piece("facets", at + Vector3(0.12 * j - 0.16, 0.22 + sin(j) * 0.11, 0.21), Vector3(0.16,0.14,0.16), Color("#ffa82c") if side == 1 else Color("#ff6771"))
		for k in 8:
			_piece("facets", Vector3(side * (0.8 + k * 0.57), 0.36, -4.54), Vector3(0.92, 0.67, 0.82), Color("#439738"))
	# Stone well at the head of the path.
	var well := Vector3(0, 0.14, -3.31)
	_piece("prism", well + Vector3.UP * 0.27, Vector3(1.18,0.54,1.18), STONE)
	_piece("prism", well + Vector3.UP * 0.55, Vector3(1.04,0.04,1.04), Color("#236987"))
	for k in 12:
		var angle := TAU * k / 12
		_piece("box", well + Vector3(0.53*cos(angle),0.56,0.53*sin(angle)), Vector3(0.24,0.22,0.27), STONE.lightened(0.15 + (k%2)*0.12), Vector3(0,-angle,0))
	for side in [-1,1]:
		_piece("prism", well + Vector3(side*0.55,0.79,0), Vector3(0.1,1.33,0.1), DARK_WOOD)
	_roof(well + Vector3.UP * 1.14, 0.47, Color("#ef9426"))
	if show_inventory:
		_livestock()
	else:
		_hen(Vector3(2.31, 0.14, -1.45), Color("#b9713e"))
		_hen(Vector3(3.75, 0.14, -1.45), Color("#e8b976"))
		for x in [-4.5, -2.32]:
			_rice_plot(Vector3(x, 0.14, 2.28), x < -3)
	_house(Vector3(-2.65, 0.14, -2.8), false)
	_house(COOP_ORIGIN, true)
	_htx_stall()
	_kitchen_stall()
	Details.new().build(self)
	_clay_jar(Vector3(-3.94, 0.14, -1.47), 1.0)
	_clay_jar(Vector3(-4.24, 0.14, -1.25), 0.72)
	_pond()
	_tree(Vector3(-5.85, 0.13, -2.55), 1.13)
	_tree(Vector3(-4.2, 0.13, -4.45), 0.88)
	_tree(Vector3(1.1, 0.13, -4.45), 1.02)
	_tree(Vector3(5.3, 0.13, -2.8), 0.92)
	for index in 6:
		var x := 1.74 + index * 0.65
		_piece("prism", Vector3(x, 0.36, -0.84), Vector3(0.12, 0.46, 0.12), BAMBOO)
	_piece("box", Vector3(3.37, 0.34, -0.84), Vector3(3.3, 0.09, 0.075), BAMBOO)
	_piece("box", Vector3(3.37, 0.48, -0.84), Vector3(3.3, 0.09, 0.075), BAMBOO)
	for index in 5:
		var x := -5.48 + index * 0.60
		var z := -0.34 + (index % 2) * 0.28
		_piece("detail", Vector3(x, 0.16, z), Vector3(0.27, 0.11, 0.22), STONE, Vector3(0, index * 0.76, 0))
	for at in [Vector3(3.9, 0.14, -0.2), Vector3(5.34, 0.14, -0.4), Vector3(0.91, 0.14, -4.01), Vector3(2.15, 0.14, 4.62)]:
		_leaves(at)
	if not show_inventory:
		_farmer(Vector3(-0.25, 0.15, 1.22))

func _tile_mesh() -> ArrayMesh:
	# Bevel the edges of a shared unit shingle so the highlight follows its lip.
	var cube := BoxMesh.new()
	cube.subdivide_width = 3
	cube.subdivide_depth = 3
	cube.subdivide_height = 3
	var arrays := cube.get_mesh_arrays()
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	for k in points.size():
		var p := points[k]
		var core := p.clamp(Vector3.ONE * -0.34,Vector3.ONE * 0.34)
		var normal := (p-core).normalized()
		points[k] = core + normal*0.16
		normals[k] = normal
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_NORMAL] = normals
	var result := ArrayMesh.new()
	result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	return result

func _trim(origin: Vector3, m: float, coop: bool) -> void:
	var trim := Color("#28748a") if coop else Color("#af4c1f")
	for side in [-1,1]:
		for k in 5:
			var angle := 0.16 + k*0.176
			for end in [-1,1]:
				var at := Vector3(end*1.62,0.94+0.96*cos(angle),side*1.58*sin(angle))
				_piece("tile",origin+at*m,Vector3(0.18,0.24,0.44)*m,trim,Vector3(side*angle*0.84,0,0))
		for k in 6:
			var pos := Vector3(-1.12 + 0.45*k,0.14,side*1.005)
			_piece("masonry",origin+pos*m,Vector3(0.44,0.28,0.20)*m,STONE.lightened(0.08*(k%3)))
		for k in 4:
			var pos := Vector3(1.35,0.14,-0.72+0.48*k)
			_piece("masonry",origin+pos*m,Vector3(0.18,0.28,0.46)*m,STONE.lightened(0.08*(k%3)))
		var light := origin + Vector3(side*0.52,1.09,1.24)*m
		_piece("facets",light,Vector3(0.21,0.28,0.21)*m,Color("#ffbd39"))
		for y in [-0.13,0.13]:
			_piece("prism",light+Vector3.UP*y*m,Vector3(0.14,0.06,0.14)*m,DARK_WOOD)
	for k in 5:
		var angle := (k-2)*0.66
		var arch := Vector3(sin(angle)*0.46,0.89+cos(angle)*0.46,1.17)
		_piece("tile",origin+arch*m,Vector3(0.32,0.145,0.20)*m,trim.lightened(0.08),Vector3(0,0,-angle))
	if coop:
		for k in 4:
			_piece("tile",origin+Vector3(0,0.18-k*0.035,1.16+k*0.16)*m,Vector3(0.72,0.095,0.15)*m,BAMBOO)
		_piece("prism",origin+Vector3(1.36,1.35,0)*m,Vector3(0.72,0.13,0.72)*m,DARK_WOOD,Vector3(0,0,PI/2))
		for k in 3:
			_piece("tile",origin+Vector3(1.45,1.17+k*0.17,0)*m,Vector3(0.11,0.072,0.52)*m,BAMBOO)

func _roof(origin: Vector3, amount: float, tint: Color) -> void:
	for side in [-1, 1]:
		for row in 5:
			var angle := 0.16 + row * 0.176
			var center := Vector3(0, 0.96 * cos(angle), side * 1.58 * sin(angle))
			var tilt := Vector3(side * angle * 0.84, 0, 0)
			_piece("box", origin + center * amount, Vector3(3.28, 0.16, 0.43) * amount, tint.darkened(0.22), tilt)
			var n := 8 + row % 2
			var pitch := 3.27 / n
			for k in n:
				var x := (k - (n - 1)*0.5)*pitch
				var upturn := pow(absf(x)/1.6, 4.0)*0.088
				var at := center + Vector3(x, 0.092 + upturn, side * 0.024)
				var tile_color := tint.lightened(((row + k * 7) % 4) * 0.035)
				_piece("glaze", origin + at * amount, Vector3(pitch*.993,.17,.455)*amount,tile_color,tilt)
				if row == 4:
					_piece("board",origin+(at+Vector3(0,-.16,side*.085))*amount,Vector3(pitch,.134,.16)*amount,tint.darkened(.38),tilt)
	_piece("prism", origin + Vector3.UP * amount * 1.084, Vector3(0.23, 3.5, 0.23) * amount, tint.lightened(0.14), Vector3(0, 0, PI / 2))

func _house(origin: Vector3, coop: bool) -> void:
	var m := 0.77 if coop else 1.0
	_trim(origin,m,coop)
	_piece("plaster", origin + Vector3.UP * 0.76 * m, Vector3(2.7,1.44,2.01) * m, Color("#ffda86"))
	_piece("prism", origin + Vector3.UP * 1.45 * m, Vector3(0.84,2.65,1.97) * m, Color("#f5bb62"), Vector3(0,0,PI/2))
	if not coop:
		for k in 4:
			var cap := k == 3
			var brick := Vector3(0.47,0.135,0.41) if cap else Vector3(0.36,0.165,0.33)
			_piece("masonry", origin + Vector3(0.89,1.93+k*0.146,-0.34), brick, STONE.lightened(0.23 if cap else k * 0.045))
		_piece("box",origin + Vector3(0.89,2.44,-0.34),Vector3(0.31,0.02,0.26),DARK_WOOD)
		for panel in 5:
			_piece("board",origin + Vector3(1.36,0.79,panel*0.35-0.72),Vector3(0.054,1.4,0.31),Color("#eebc68"))
		for panel in 6:
			_piece("board",origin + Vector3((panel-2.5)*0.114,0.57,1.102),Vector3(0.103,0.94,0.038),Color("#9e5027"))
		for y in [0.27,0.92]:
			_piece("box",origin + Vector3(0,y,1.14),Vector3(0.72,0.07,0.055),BAMBOO)
		_piece("facets",origin + Vector3(0.21,0.65,1.19),Vector3.ONE*0.116,Color("#ffbf37"))
		for side in [-1,1]:
			for flower in 5:
				var pos := Vector3(side*0.84+(flower-2)*0.112,0.65,1.207)
				_piece("facets",origin+pos,Vector3(0.153,0.14,0.13),Color("#559133"))
				_piece("facets",origin+pos+Vector3.UP*0.063,Vector3.ONE*0.092,Color("#ff5069") if flower%2 else Color("#ffed99"))
	_roof(origin + Vector3.UP * 0.98 * m, m, Color("#18839f") if coop else Color("#ed741b"))
	for x in [-1.28, 1.28]:
		for z in [-0.97, 0.97]:
			_piece("prism", origin + Vector3(x,0.74,z) * m, Vector3(0.23,1.5,0.23) * m, DARK_WOOD)
			_piece("box", origin + Vector3(x,0.19,z) * m, Vector3(0.36,0.38,0.36) * m, STONE)
	_piece("box", origin + Vector3(0,0.47,1.03) * m, Vector3(0.80,0.94,0.11) * m, DARK_WOOD)
	_piece("prism", origin + Vector3(0,0.92,1.04) * m, Vector3(0.8,0.11,0.8) * m, DARK_WOOD, Vector3(PI/2,0,0))
	for x in [-0.84,0.84]:
		_piece("box", origin + Vector3(x,0.83,1.02) * m, Vector3(0.56,0.59,0.09)*m,DARK_WOOD)
		_piece("pane", origin + Vector3(x,0.83,1.065) * m, Vector3(0.43,0.44,0.06)*m,Color("#84e0e1"))
		_piece("box", origin + Vector3(x,0.83,1.11) * m, Vector3(0.068,0.5,0.05)*m,BAMBOO)
		_piece("box", origin + Vector3(x,0.53,1.12) * m, Vector3(0.67,0.13,0.27)*m,BAMBOO)
	for k in 2:
		_piece("masonry", origin + Vector3(0,0.18 - k * 0.09,1.18 + k * 0.24) * m, Vector3(1.21,0.16,0.3)*m,STONE.lightened(0.17))

func _htx_stall() -> void:
	_piece("box", HTX_ORIGIN + Vector3.UP * 0.06, Vector3(1.36, 0.12, 1.14), EARTH)
	for x in [-0.56, 0.56]:
		for z in [-0.43, 0.43]:
			_piece("box", HTX_ORIGIN + Vector3(x, 0.65, z), Vector3(0.09, 1.18, 0.09), DARK_WOOD)
	_piece("box", HTX_ORIGIN + Vector3(0, 0.60, 0.29), Vector3(1.25, 0.14, 0.41), BAMBOO)
	_roof(HTX_ORIGIN + Vector3.UP * 0.91, 0.55, Color("#ef4952"))
	_piece("box", HTX_ORIGIN + Vector3(0, 1.13, 0.57), Vector3(1.41, 0.18, 0.08), DARK_WOOD)
	for k in 6:
		_piece("facets", HTX_ORIGIN + Vector3(k * 0.18 - 0.45,0.76,0.43), Vector3(0.19,0.18,0.19), Color("#ed4931") if k < 3 else Color("#89d23a"))
	for k in 7:
		var edge := Vector3((k-3)*0.222,1.22,0.675)
		_piece("tile",HTX_ORIGIN+edge,Vector3(0.22,0.18,0.12),Color("#ffe5a4") if k%2 else Color("#bc3921"))
	var sign := Label3D.new()
	sign.text = "HTX"
	sign.font_size = 41
	sign.pixel_size = 0.006
	sign.modulate = Color("#fff0d1")
	sign.outline_size = 6
	sign.position = HTX_ORIGIN + Vector3(0, 0.992, 0.919)
	add_child(sign)

func show_kitchen(art: Node3D = null) -> void:
	kitchen_selected = art != null
	var shell := get_node("KitchenSet") as Node3D
	shell.visible = not kitchen_selected
	if kitchen_selected:
		steam.hide()
		meal.hide()
		soup.hide()
		art.transform = shell.transform
		art.show()

func _kitchen_stall() -> void:
	_roof(KITCHEN_ORIGIN+Vector3(0,0.96,-0.38),0.49,Color("#c74b26"))
	for side in [-1,1]:
		_piece("prism",KITCHEN_ORIGIN+Vector3(side*0.67,0.64,-0.13),Vector3(0.10,1.3,0.10),DARK_WOOD)
	for k in 4:
		_piece("tile", KITCHEN_ORIGIN+Vector3(-0.51,1.31+0.16*k,-0.46),Vector3(0.29,0.16,0.26),STONE.lightened(0.09*(k%2)))
	var kitchen := preload("res://art/KitchenSet.tscn").instantiate() as Node3D
	kitchen.position = KITCHEN_ORIGIN + Vector3.UP * 0.16
	kitchen.scale = Vector3.ONE * 0.31
	add_child(kitchen)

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
	_piece("edge", center + Vector3.UP * 0.085, Vector3(4.25, 0.04, 3.21), Color("#52dadd"))
	_piece("edge", center + Vector3.UP * 0.107, Vector3(3.70, 0.005, 2.67), Color("#199da9"))
	for k in 24:
		var a := TAU*k/24.0
		var at := center + Vector3(1.86*cos(a),0.114,1.38*sin(a))
		_piece("facets",at,Vector3(0.34,0.008,0.086),Color("#74e0cd"),Vector3(0,PI/2-a,0))
	for k in 11:
		var a := 0.3 + k*0.103
		var pos := center+Vector3(2.13*cos(a),0.08,1.61*sin(a))
		_piece("cone",pos+Vector3.UP*0.21,Vector3(0.12,0.54,0.09),Color("#539540"),Vector3(0,0,sin(k)*0.45))
		if k%3 == 0:
			_piece("prism",pos+Vector3.UP*0.32,Vector3(0.028,0.65,0.028),Color("#6b8d36"))
			_piece("facets",pos+Vector3.UP*0.64,Vector3(0.085,0.24,0.085),Color("#9c592b"))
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

func _tree(origin: Vector3, amount: float) -> void:
	# Far trees remain batched. Group the nearby canopy around its trunk.
	var sway := show_inventory and absf(origin.x) < 6 and absf(origin.z) < 5
	if sway:
		_flush_batches()
	_piece("prism", origin + Vector3.UP * 0.63 * amount, Vector3(0.31, 1.28, 0.31) * amount, DARK_WOOD)
	var crown := Node3D.new() if sway else null
	if sway:
		_flush_batches()
		crown.position = origin + Vector3.UP * amount * 0.8
		add_child(crown)
		crown_groups.append(crown)
		origin -= crown.position
	for index in 6:
		var angle := index * TAU / 6.0
		var point := origin + Vector3(cos(angle) * 0.49, 1.43 + (index % 3) * 0.17, sin(angle) * 0.46) * amount
		if amount > 1.05:
			_piece("foliage", point + Vector3(0.19, -0.075, 0.50) * amount, Vector3.ONE * 0.25, Color("#ff8927"))
		for j in 3:
			var leaf_at := point + Vector3(0.46*cos(angle+j*0.52), 0.24*j-0.15, 0.46*sin(angle+j*0.52))*amount
			_piece("foliage",leaf_at,Vector3(0.58,0.42,0.61)*amount,Color("#1d833f").lightened(j*0.052),Vector3(0.23,angle,0.24))
		var width := 1.18 + (index % 2) * 0.19
		_piece("foliage", point, Vector3(width, 1.18, width * 0.92) * amount,
			Color("#207a39").lightened(index * 0.037), Vector3(0.12, angle, 0.17))
	_piece("foliage", origin + Vector3(0.10, 2.15, -0.04) * amount,
		Vector3(1.22, 0.85, 1.14) * amount, Color("#58af3c"))

	if sway:
		_flush_batches(crown)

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
	for x in [-0.095, 0.095]:
		_piece("facets", origin + Vector3(x,0.93,0.195), Vector3(0.044,0.073,0.05), DARK_WOOD)
		_piece("facets", origin + Vector3(x,0.08,0.05), Vector3(0.21,0.16,0.32), DARK_WOOD.darkened(0.45))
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
	badge.add_theme_stylebox_override("panel", _rounded(Color("#fff4d9")))
	layer.add_child(badge)
	badge.position = Vector2(18, 14)
	region_label = Label.new()
	region_label.add_theme_color_override("font_color", Color("#3f3425"))
	region_label.add_theme_font_size_override("font_size", 17)
	badge.add_child(region_label)
	if show_inventory:
		var wallet := PanelContainer.new()
		layer.add_child(wallet)
		wallet.add_theme_stylebox_override("panel", _rounded(Color("#214937ec")))
		wallet.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
		wallet.grow_horizontal = Control.GROW_DIRECTION_BEGIN
		wallet.offset_top = 12
		wallet.offset_right = -16
		wallet.add_child(resources)
		resources.add_theme_color_override("font_color", Color("#fff2b4"))
		resources.add_theme_font_size_override("font_size", 16)

func _dock_button(text: String) -> Button:
	var control := Button.new()
	control.text = text
	control.custom_minimum_size = Vector2(88, 48)
	control.add_theme_font_size_override("font_size", 17)
	control.add_theme_color_override("font_color", Color("#3f3425"))
	control.add_theme_color_override("font_hover_color", Color("#3f3425"))
	control.add_theme_color_override("font_pressed_color", Color("#fff2cd"))
	control.add_theme_color_override("font_focus_color", Color("#3f3425"))
	control.add_theme_stylebox_override("normal", _rounded(Color("#fff4d9")))
	control.add_theme_stylebox_override("hover", _rounded(Color("#fff0d0")))
	control.add_theme_stylebox_override("pressed", _rounded(Color("#126764")))
	return control

func _rounded(color: Color) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = color
	style.shadow_size = 3
	style.shadow_color = Color("#46291260")
	style.set_corner_radius_all(16)
	style.content_margin_left = 16
	style.content_margin_right = 16
	style.content_margin_top = 8
	style.content_margin_bottom = 8
	return style

func _unhandled_input(event: InputEvent) -> void:
	if life != null and event is InputEventMouseButton and event.pressed:
		life.begin(event)
		return
	if not event is InputEventMouseButton or event.button_index != MOUSE_BUTTON_LEFT or event.pressed:
		return
	var ray_origin := camera.project_ray_origin(event.position)
	var direction := camera.project_ray_normal(event.position)
	if show_inventory and AABB(Vector3(-0.7,0.14,-4.0),Vector3(1.4,1.8,1.4)).intersects_ray(ray_origin, direction) != null:
		work_requested.emit()
	elif show_inventory and AABB(STORE + Vector3(-1.45,0,-1.08),Vector3(2.9,2.0,2.16)).intersects_ray(ray_origin, direction) != null:
		inventory_requested.emit()
	elif KITCHEN_HITBOX.intersects_ray(ray_origin, direction) != null:
		_pick_region(4)
	elif HTX_HITBOX.intersects_ray(ray_origin, direction) != null:
		_pick_region(3)
	elif life != null and sidebar == 0 and life.pick_animal(event.position):
		pass
	elif COOP_HITBOX.intersects_ray(ray_origin, direction) != null:
		_pick_region(2)
	elif POND_HITBOX.intersects_ray(ray_origin, direction) != null:
		_pick_region(1)
	elif sidebar > 0 and GARDEN_HITBOX.intersects_ray(ray_origin, direction) != null:
		_pick_region(0)
	elif not _pick_plot(ray_origin, direction):
		if GARDEN_HITBOX.intersects_ray(ray_origin, direction) != null:
			_pick_region(0)
		elif life != null and sidebar == 0:
			life.walk_to(ray_origin, direction)
		else:
			return
	get_viewport().set_input_as_handled()

func _pick_plot(ray: Vector3, direction: Vector3) -> bool:
	var plot := plot_at(ray, direction)
	if plot.is_empty():
		return false
	job_requested.emit("plot:" + str(plot.id))
	return true

func plot_at(ray: Vector3, direction: Vector3) -> Dictionary:
	# Use the soil surface, leaving paths between rows for the garden overview.
	for plot in last_crops:
		var center := plot_position(plot)
		var hit := false
		if plot.x >= 3:
			# Keep the full tap area on expansion land, including sloped edges.
			hit = AABB(center - CELL * 0.5, CELL).intersects_ray(ray, direction) != null
		else:
			var at = Plane(Vector3.UP, center.y).intersects_ray(ray, direction)
			hit = at != null and absf(at.x - center.x) < CELL.x * 0.47 and absf(at.z - center.z) < CELL.z * 0.42
		if hit:
			return plot
	return {}

func _pick_region(index: int) -> void:
	_select_region(index)
	room_requested.emit(index)

func _select_region(index: int) -> void:
	for slot in tabs.size():
		tabs[slot].set_pressed_no_signal(slot == index)
	region_label.text = DESCRIPTIONS[index]
	marker.position = REGIONS[index] + Vector3(0, 0.058 if show_inventory else 0.32, 0)
	var region_scale := [Vector3(4.85, 1.0, 3.84), Vector3(4.45, 1.0, 3.4), Vector3(4.1, 1.0, 3.35), Vector3(1.85, 1.0, 1.65), Vector3(1.92, 1.0, 1.70)]
	marker.scale = region_scale[index]
	marker.visible = not show_inventory or sidebar > 0
