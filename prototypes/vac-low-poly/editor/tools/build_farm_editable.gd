extends SceneTree
## One-off editor authoring tool. The resulting PackedScene has no script.
## Run from the low-poly project after importing assets:
## godot --headless --path . --script res://editor/tools/build_farm_editable.gd

class FarmAuthor:
	extends "res://farm.gd"

	var author_root := Node3D.new()
	var bucket: Node3D
	var zones: Dictionary[String, Node3D] = {}
	var paint_by_hex: Dictionary[String, StandardMaterial3D] = {}
	var props_ok := true

	func add_owned(parent: Node, child: Node, node_name: String) -> void:
		child.name = node_name
		parent.add_child(child)
		child.owner = author_root

	func zone(node_name: String, anchor := Vector3.ZERO) -> Node3D:
		var group := Node3D.new()
		group.position = anchor
		add_owned(author_root, group, node_name)
		return group

	func instance_art(parent: Node3D, node_name: String, file: String, anchor: Vector3,
			tilt := Vector3.ZERO) -> void:
		var packed := load("res://art/" + file + ".glb") as PackedScene
		if packed == null:
			push_error("FarmEditable asset missing: " + file)
			props_ok = false
			return
		var part := packed.instantiate() as Node3D
		if part == null:
			push_error("FarmEditable asset root is not Node3D: " + file)
			props_ok = false
			return
		part.position = anchor
		part.rotation = tilt
		add_owned(parent, part, node_name)

	func _piece(shape: String, point: Vector3, dimensions: Vector3, color: Color,
			tilt := Vector3.ZERO) -> void:
		var group := bucket
		if group == null:
			if shape == "box" and is_equal_approx(dimensions.x, MAP_SIDE):
				group = zones["NenDat"]
			elif shape == "box" and (is_equal_approx(dimensions.z, 9.7) or is_equal_approx(dimensions.x, 10.65)):
				group = zones["LoiDi"]
			elif shape == "prism" or shape == "box":
				group = zones["HangRao"]
			else:
				group = zones["DaTrangTri"]
		var paint_key := color.to_html(false)
		if not paint_by_hex.has(paint_key):
			var paint := StandardMaterial3D.new()
			paint.resource_name = "Mau_" + paint_key
			paint.albedo_color = Color.html(paint_key)
			paint.roughness = 0.92
			paint_by_hex[paint_key] = paint
		var piece := MeshInstance3D.new()
		piece.mesh = meshes[shape]
		piece.material_override = paint_by_hex[paint_key]
		piece.transform = Transform3D(Basis.from_euler(tilt).scaled_local(dimensions), point - group.position)
		add_owned(group, piece, "Khoi_%03d" % (group.get_child_count() + 1))

	func _house(origin: Vector3, coop: bool) -> void:
		bucket = zone("ChuongGa" if coop else "NhaChinh", origin)
		super._house(origin, coop)
		bucket = null

	func _htx_stall() -> void:
		bucket = zone("QuayHTX", HTX_ORIGIN)
		super._htx_stall()
		for child in get_children():
			if child is Label3D:
				var label := child as Label3D
				remove_child(label)
				label.position -= HTX_ORIGIN
				add_owned(bucket, label, "BienHTX")
		bucket = null

	func _kitchen_stall() -> void:
		bucket = zone("BepCui", KITCHEN_ORIGIN)
		super._kitchen_stall()
		bucket = null

	func _clay_jar(origin: Vector3, amount: float) -> void:
		var group := zones["ChumDat"]
		bucket = Node3D.new()
		bucket.position = origin
		add_owned(group, bucket, "Chum_%02d" % (group.get_child_count() + 1))
		super._clay_jar(origin, amount)
		bucket = null

	func _rice_plot(origin: Vector3, mature: bool) -> void:
		var group := zones["Vuon"]
		bucket = Node3D.new()
		bucket.position = origin
		add_owned(group, bucket, "LuaChin" if mature else "LuaDangLon")
		super._rice_plot(origin, mature)
		bucket = null

	func _pond() -> void:
		bucket = zone("Ao", Vector3(2.65, 0.15, 2.3))
		super._pond()
		bucket = null

	func _tree(origin: Vector3, amount: float) -> void:
		var group := zones["CayBongMat"]
		bucket = Node3D.new()
		bucket.position = origin
		add_owned(group, bucket, "Cay_%02d" % (group.get_child_count() + 1))
		super._tree(origin, amount)
		bucket = null

	func _leaves(origin: Vector3) -> void:
		var group := zones["BuiLa"]
		bucket = Node3D.new()
		bucket.position = origin
		add_owned(group, bucket, "Bui_%02d" % (group.get_child_count() + 1))
		super._leaves(origin)
		bucket = null

	func _hen(origin: Vector3, feathers: Color) -> void:
		var group := zones["GaTrangTri"]
		bucket = Node3D.new()
		bucket.position = origin
		add_owned(group, bucket, "Ga_%02d" % (group.get_child_count() + 1))
		super._hen(origin, feathers)
		bucket = null

	func _farmer(origin: Vector3) -> void:
		var farmer := zone("DienChu", origin)
		instance_art(farmer, "AoThan", "farmer_work_shirt", Vector3(0, 0.27, 0))
		instance_art(farmer, "Dau", "farmer_head", Vector3(0, 0.70, 0))
		var hat_tilt := Vector3(-0.12, 0, 0.1)
		var hat_anchor := Vector3(0, 1.16, 0) - Basis.from_euler(hat_tilt) * Vector3(0, 0.17, 0)
		instance_art(farmer, "NonLa", "farmer_conical_hat", hat_anchor, hat_tilt)
		for side in [-1, 1]:
			var suffix := "Trai" if side < 0 else "Phai"
			instance_art(farmer, "OngQuan" + suffix, "farmer_trouser_leg", Vector3(side * 0.12, 0.01, 0))
			instance_art(farmer, "TayAo" + suffix, "farmer_work_sleeve", Vector3(side * 0.276, 0.34, 0.02))

	func author_lighting() -> void:
		var view := Camera3D.new()
		view.projection = Camera3D.PROJECTION_ORTHOGONAL
		view.size = 13.8
		view.current = true
		view.v_offset = -0.15
		view.transform = Transform3D(Basis.looking_at(Vector3(0, 0.30, 0) - CAMERA_OFFSET), CAMERA_OFFSET)
		add_owned(author_root, view, "CameraToanCanh")
		var sky := WorldEnvironment.new()
		sky.environment = Environment.new()
		sky.environment.background_mode = Environment.BG_COLOR
		sky.environment.background_color = Color("#e9d5b4")
		sky.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
		sky.environment.ambient_light_color = Color("#f4e9d7")
		sky.environment.ambient_light_energy = 0.48
		add_owned(author_root, sky, "AnhSangNen")
		var sun := DirectionalLight3D.new()
		sun.rotation_degrees = Vector3(-55.0, -36.0, 0.0)
		sun.light_color = Color("#ffe9c4")
		sun.light_energy = 0.58
		sun.shadow_enabled = true
		add_owned(author_root, sun, "NangAm")

	func bake() -> Error:
		author_root.name = "FarmEditable"
		for node_name in ["NenDat", "LoiDi", "Vuon", "HangRao", "DaTrangTri",
				"ChumDat", "CayBongMat", "BuiLa", "GaTrangTri"]:
			zones[node_name] = zone(node_name)
		# No _ready(): extract the original baked visual pieces directly.
		_make_meshes()
		_make_farm()
		author_lighting()
		if not props_ok:
			return ERR_CANT_OPEN
		var packed := PackedScene.new()
		var result := packed.pack(author_root)
		if result != OK:
			return result
		return ResourceSaver.save(packed, "res://editor/FarmEditable.tscn")


func _initialize() -> void:
	var author := FarmAuthor.new()
	var result := author.bake()
	var count := author.author_root.find_children("*", "", true, true).size()
	print("FARM_EDITABLE_BAKE result=%d nodes=%d" % [result, count])
	author.author_root.free()
	author.free()
	quit(0 if result == OK else 1)
