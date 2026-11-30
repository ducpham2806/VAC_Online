extends Node3D
## Display only. The board snapshot controls which hens and eggs are visible.

const CAMERA_OFFSET := Vector3(10.0, 10.0, 13.5)
const PENS := [Vector3(-2.15, 0.12, 1.04), Vector3(2.15, 0.12, 1.04)]
const CLAY := Color("#ae573d")
const STRAW := Color("#e3b66a")
const TIMBER := Color("#75482f")
const BAMBOO := Color("#ba854d")

var camera: Camera3D
var hens: Array[Node3D] = []
var eggs: Array[Node3D] = []
var shapes := {}
var materials: Dictionary[Color, StandardMaterial3D] = {}

func _ready() -> void:
	var box := BoxMesh.new()
	box.size = Vector3.ONE
	var post := CylinderMesh.new()
	post.radial_segments = 16
	post.rings = 0
	post.top_radius = 0.5
	post.bottom_radius = 0.5
	post.height = 1.0
	var cone := post.duplicate() as CylinderMesh
	cone.top_radius = 0.0
	var edge := post.duplicate() as CylinderMesh
	edge.radial_segments = 24
	edge.bottom_radius = 0.485
	var braid := TorusMesh.new()
	braid.inner_radius = 0.35
	braid.outer_radius = 0.5
	braid.rings = 20
	braid.ring_segments = 6
	var sphere := SphereMesh.new()
	sphere.radius = 0.5
	sphere.height = 1.0
	sphere.radial_segments = 12
	sphere.rings = 7
	var arrays := sphere.get_mesh_arrays()
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	surface.set_smooth_group(-1)
	for index in indices:
		surface.add_vertex(points[index])
	surface.generate_normals()
	shapes = {
		"box": box, "post": post, "cone": cone, "round": surface.commit(),
		"edge": edge, "braid": braid,
	}
	_light()
	_yard()
	_build_slots()

func _build_slots() -> void:
	for index in PENS.size():
		_pen(PENS[index], index)

func _light() -> void:
	camera = Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 10.60
	camera.position = CAMERA_OFFSET
	add_child(camera)
	camera.look_at(Vector3(0.0, -0.17, 0.0))
	# Leave room for the schedule cards on the bottom edge.
	camera.v_offset = -0.81
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color("#e9d5b4")
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color("#f4e9d7")
	world.environment.ambient_light_energy = 0.48
	add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, -36, 0)
	sun.light_color = Color("#ffe9c4")
	sun.light_energy = 0.58
	sun.shadow_enabled = true
	add_child(sun)

func _piece(parent: Node3D, shape: String, at: Vector3, dimensions: Vector3, tint: Color, rotation := Vector3.ZERO) -> void:
	var mesh := MeshInstance3D.new()
	mesh.mesh = shapes[shape]
	if not materials.has(tint):
		var paint := StandardMaterial3D.new()
		paint.albedo_color = tint
		paint.roughness = 0.94
		materials[tint] = paint
	mesh.material_override = materials[tint]
	mesh.transform = Transform3D(Basis.from_euler(rotation).scaled_local(dimensions), at)
	parent.add_child(mesh)

func _group(parent: Node3D, at: Vector3) -> Node3D:
	var group := Node3D.new()
	group.position = at
	parent.add_child(group)
	return group

func _yard() -> void:
	var corner := Vector3(0, PI / 8, 0)
	_piece(self, "edge", Vector3(0, -0.42, 0), Vector3(10.9, 0.58, 7.9), CLAY.darkened(0.2), corner)
	_piece(self, "edge", Vector3(0, -0.08, 0), Vector3(11, 0.15, 8), Color("#888c57"), corner)
	_piece(self, "box", Vector3(0, 0.01, 1.25), Vector3(7.8, 0.05, 3.4), Color("#c29d66"))
	_piece(self, "edge", Vector3(0, -0.69, 0), Vector3(10.57, 0.10, 7.66), CLAY.darkened(0.31), corner)
	var shed := _group(self, Vector3(0, 0, -1.84))
	_piece(shed, "box", Vector3(0, 0.64, 0), Vector3(5.1, 1.27, 1.72), BAMBOO)
	for x in range(-7, 8):
		_piece(shed, "box", Vector3(x * 0.33, 0.70, 0.87), Vector3(0.045, 1.19, 0.048), TIMBER.lightened(0.16))
	for x in [-1.55, 1.55]:
		_piece(shed, "box", Vector3(x, 0.56, 0.895), Vector3(1.01, 1.13, 0.12), TIMBER)
		_piece(shed, "box", Vector3(x, 0.52, 0.90), Vector3(0.86, 1.02, 0.13), TIMBER.darkened(0.22))
		_piece(shed, "box", Vector3(x, 0.08, 1.08), Vector3(1.04, 0.15, 0.65), BAMBOO)
		_piece(shed, "box", Vector3(x, 0.043, 1.35), Vector3(1.12, 0.09, 0.27), TIMBER.lightened(0.20))
	for side in [-1, 1]:
		var slope: float = side * 0.48
		_piece(shed, "box", Vector3(0, 1.57, side * 0.58), Vector3(5.55, 0.13, 1.42), CLAY, Vector3(slope, 0, 0))
		for x in range(-8, 9):
			_piece(shed, "post", Vector3(x * 0.31, 1.61, side * 0.60), Vector3(0.096, 1.28, 0.096), CLAY.lightened(0.055 + 0.032 * (x % 3)), Vector3(PI / 2 + slope, 0, 0))
		_piece(shed, "box", Vector3(0, 1.30, side * 1.205), Vector3(5.58, 0.16, 0.115), CLAY.darkened(0.18))
	_piece(shed, "post", Vector3(0, 1.91, 0), Vector3(0.16, 5.62, 0.16), CLAY.darkened(0.12), Vector3(0, 0, PI / 2))
	for x in [-4.0, 4.05]:
		var tree := _group(self, Vector3(x, 0, -1.43))
		_piece(tree, "post", Vector3(0, 0.76, 0), Vector3(0.24, 1.52, 0.24), TIMBER)
		for index in range(6):
			var angle := index * TAU / 6
			var point := Vector3(cos(angle) * 0.43, 1.51 + 0.15 * (index % 3), sin(angle) * 0.40)
			var size := 1.08 + 0.10 * (index % 2)
			_piece(tree, "round", point, Vector3(size, 1.04, size * 0.92),
				Color("#697b48").lightened(index * 0.037), Vector3(0.14, angle, 0.17))
		_piece(tree, "round", Vector3(0.06, 2.02, -0.04), Vector3(1.12, 0.78, 1.08), Color("#829256"))
	for index in range(5):
		var x := -3.95 + index * 0.40
		_piece(self, "round", Vector3(x, 0.02, 2.76), Vector3(0.30, 0.20, 0.24), Color("#a08d6a"))

	for at in [Vector3(-3.88, 0.0, 1.96), Vector3(-3.75, 0.0, -0.8), Vector3(4.24, 0.0, 0.52)]:
		for side in [-1, 1]:
			_piece(self, "cone", at + Vector3(side * 0.06, 0.12, 0),
				Vector3(0.09, 0.30, 0.09), Color("#657744"), Vector3(0.17, 0, side * 0.47))

func _pen(origin: Vector3, index: int) -> void:
	var pen := _group(self, origin)
	_piece(pen, "box", Vector3(0, -0.04, 0), Vector3(3.39, 0.13, 2.58), BAMBOO.darkened(0.18))
	_piece(pen, "box", Vector3(0, 0.025, 0), Vector3(3.24, 0.045, 2.45), STRAW.darkened(0.12))
	for x in [-1.54, 1.54]:
		_piece(pen, "box", Vector3(x, 0.28, 0.0), Vector3(0.105, 0.105, 2.50), BAMBOO)
		for z in [-1.21, 0.0, 1.21]:
			_piece(pen, "post", Vector3(x, 0.26, z), Vector3(0.16, 0.56, 0.16), TIMBER)
	_piece(pen, "box", Vector3(0, 0.28, -1.2), Vector3(3.18, 0.10, 0.13), BAMBOO)
	var nest := _group(pen, Vector3(0.72, 0.12, 0.31))
	_piece(nest, "post", Vector3.ZERO, Vector3(0.83, 0.17, 0.71), TIMBER)
	_piece(nest, "post", Vector3.UP * 0.08, Vector3(0.76, 0.13, 0.63), STRAW)
	_piece(nest, "braid", Vector3.UP * 0.13, Vector3(0.85, 0.56, 0.74), STRAW.darkened(0.28))
	var clutch := _group(nest, Vector3.UP * 0.19)
	_piece(clutch, "round", Vector3(-0.10, 0, 0), Vector3(0.23, 0.27, 0.22), Color("#fff1c8"), Vector3(0, 0, 0.28))
	_piece(clutch, "round", Vector3(0.12, 0.01, 0.04), Vector3(0.20, 0.26, 0.19), Color("#f6d6a1"), Vector3(0, 0, -0.30))
	eggs.append(clutch)
	var bird := _group(pen, Vector3(-0.58, 0.07, 0.18))
	bird.rotation.y = 0.12 if index == 0 else -0.16
	var feather := Color("#b9713e") if index == 0 else Color("#e8b976")
	_piece(bird, "round", Vector3(0, 0.52, 0), Vector3(1.01, 0.77, 0.78), feather)
	_piece(bird, "round", Vector3(0.41, 0.87, 0), Vector3(0.47, 0.48, 0.45), feather.lightened(0.14))
	_piece(bird, "round", Vector3(0.40, 1.11, 0), Vector3(0.26, 0.19, 0.12), CLAY)
	_piece(bird, "round", Vector3(0.34, 1.16, 0), Vector3(0.12, 0.17, 0.10), CLAY.lightened(0.05))
	_piece(bird, "round", Vector3(0.57, 0.735, 0.04), Vector3(0.15, 0.17, 0.12), CLAY)
	_piece(bird, "cone", Vector3(0.65, 0.85, 0), Vector3(0.16, 0.24, 0.17), STRAW, Vector3(0, 0, -PI / 2))
	_piece(bird, "round", Vector3(-0.56, 0.65, 0), Vector3(0.41, 0.66, 0.40), feather.darkened(0.22), Vector3(0, 0, 0.56))
	for side in [-1, 1]:
		_piece(bird, "round", Vector3(-0.11, 0.54, side * 0.32), Vector3(0.57, 0.30, 0.19),
			feather.lightened(0.14), Vector3(0, side * 0.19, -0.23))
		_piece(bird, "round", Vector3(-0.55, 0.72, side * 0.14), Vector3(0.20, 0.48, 0.18),
			feather.darkened(0.14), Vector3(side * 0.25, 0, 0.62))
	for z in [-0.21, 0.21]:
		_piece(bird, "round", Vector3(0.48, 0.91, z), Vector3(0.083, 0.086, 0.058), TIMBER.darkened(0.40))
		_piece(bird, "post", Vector3(0.04, 0.17, z), Vector3(0.075, 0.31, 0.075), STRAW.darkened(0.32))
	hens.append(bird)

func show_board(board: Array) -> void:
	for slot in PENS.size():
		hens[slot].visible = not board.is_empty() and board[slot].stocked
		eggs[slot].visible = hens[slot].visible and board[slot].mature

func project_slot(slot: int, offset: Vector3) -> Vector2:
	return camera.unproject_position(PENS[slot] + offset)
