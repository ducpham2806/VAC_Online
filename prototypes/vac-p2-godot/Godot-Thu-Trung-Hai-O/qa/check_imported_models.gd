extends SceneTree

const ASSETS := ["noi-dat", "bat-com", "lua-dang-lon", "lua-chin", "ca-ro-dong"]
const KITCHEN_MODELS := {
	"Floor": "kitchen_earthen_floor", "RoofFrame": "kitchen_roof_frame",
	"Roof": "kitchen_clay_roof", "Stove": "clay_wood_stove",
	"PrepTable": "kitchen_prep_table", "Jar": "kitchen_earthenware_jar",
	"Tray": "kitchen_bamboo_tray", "CookingPot": "kitchen_clay_pot",
}
var meshes_by_asset := {}
var checks := 0
var failures := 0

func _initialize() -> void:
	_run.call_deferred()

func _check(condition: bool, detail: String) -> bool:
	checks += 1
	if not condition:
		failures += 1
		push_error(detail)
	return condition

func _mesh_nodes(model: Node3D) -> Array[Node]:
	var nodes := model.find_children("*", "MeshInstance3D", true, false)
	if model is MeshInstance3D:
		nodes.push_front(model)
	return nodes

func _inspect(asset: String, folder := "res://asset/") -> int:
	var path := folder + asset + ".glb"
	var file := FileAccess.open(path, FileAccess.READ)
	if not _check(file != null, "Missing source GLB: " + path):
		return 0
	var bytes := file.get_length()
	var packed := load(path) as PackedScene
	if not _check(packed != null, "Godot import is not a PackedScene: " + path):
		return bytes
	var model := packed.instantiate() as Node3D
	if not _check(model != null, "Missing 3D root: " + asset):
		return bytes
	root.add_child(model)
	var meshes: Array[Mesh] = []
	var bounds := AABB()
	var surfaces := 0
	for node in _mesh_nodes(model):
		var instance := node as MeshInstance3D
		var mesh := instance.mesh
		if not _check(mesh != null and mesh.get_surface_count() > 0, asset + ": empty mesh " + instance.name):
			continue
		var box := model.global_transform.affine_inverse() * instance.global_transform * mesh.get_aabb()
		_check(box.is_finite() and box.has_volume(), asset + ": invalid mesh bounds " + instance.name)
		bounds = box if meshes.is_empty() else bounds.merge(box)
		meshes.append(mesh)
		for index in mesh.get_surface_count():
			surfaces += 1
			var material := instance.get_active_material(index) as BaseMaterial3D
			_check(material != null and material.transparency == BaseMaterial3D.TRANSPARENCY_DISABLED
				and is_equal_approx(material.albedo_color.a, 1.0), "%s: non-opaque or missing material %s/%d" % [asset, instance.name, index])
	_check(not meshes.is_empty() and bounds.has_volume(), asset + ": no usable geometry")
	meshes_by_asset[asset] = meshes
	print("%s: %d source bytes, %d mesh nodes, %d surfaces, local AABB %s" % [asset, bytes, meshes.size(), surfaces, bounds])
	model.free()
	return bytes

func _anchor(model: Node3D, asset: String, position: Vector3, basis := Basis.IDENTITY) -> void:
	if not _check(model != null, asset + ": missing mounted model"):
		return
	_check(model.scene_file_path == "res://asset/" + asset + ".glb", asset + ": unexpected mounted source")
	_check(model.global_position.is_equal_approx(position), asset + ": unexpected anchor " + str(model.global_position))
	_check(model.global_basis.is_equal_approx(basis), asset + ": unexpected mounted orientation or scale")
	var nodes := _mesh_nodes(model)
	var reference: Array = meshes_by_asset.get(asset, [])
	if not _check(not reference.is_empty() and nodes.size() == reference.size(), asset + ": mounted mesh count differs"):
		return
	for index in nodes.size():
		var instance := nodes[index] as MeshInstance3D
		_check(instance.mesh == reference[index], "%s: mounted mesh %d does not share imported resource" % [asset, index])

func _run() -> void:
	var total := 0
	for asset in ASSETS:
		total += _inspect(asset)
	for crop_or_hen in ["waxy_corn", "mustard_greens", "ga_ri_hen"]:
		total += _inspect(crop_or_hen, "res://art/")
	var kitchen = preload("res://KitchenArt.gd").new()
	root.add_child(kitchen)
	_anchor(kitchen.get_node_or_null("NoiDat"), "noi-dat", Vector3(-0.43, 0.765, 0.28))
	_anchor(kitchen.get_node_or_null("BatCom"), "bat-com", Vector3(1.59, 1.12, 0.24))
	for part in KITCHEN_MODELS:
		var asset: String = KITCHEN_MODELS[part]
		total += _inspect(asset, "res://art/")
		var model := kitchen.get_node_or_null("KitchenSet/" + part) as Node3D
		_check(model != null and model.scene_file_path == "res://art/" + asset + ".glb", "Unexpected kitchen part " + part)
	total += _inspect("fish_soup_bowl", "res://art/")
	_check(kitchen.soup.position.is_equal_approx(kitchen.bowl.position), "Both dishes rest on the tray")
	_check(kitchen.lid.has_animation("PotLidLift"), "Missing lid animation")
	kitchen.show_state("cooking")
	var pivot := kitchen.cooking_pot.find_child("LidPivot", true, false) as Node3D
	kitchen.lid.seek(0.0, true)
	var closed := pivot.position.y
	kitchen.lid.seek(kitchen.lid.current_animation_length * 0.5, true)
	_check(pivot.position.y > closed, "Lid lifts while cooking")
	kitchen.show_state("idle")
	var garden = preload("res://GardenArt.gd").new()
	root.add_child(garden)
	if _check(garden.green_stalks.size() == 2 and garden.gold_stalks.size() == 2, "Garden: expected two pairs of rice anchors"):
		for i in 2:
			var position: Vector3 = garden.RICE_PLOTS[i] + Vector3.UP * 0.10
			_anchor(garden.green_stalks[i], "lua-dang-lon", position)
			_anchor(garden.gold_stalks[i], "lua-chin", position)
	var pond = preload("res://PondArt.gd").new()
	root.add_child(pond)
	if _check(pond.fish_models.size() == 3, "Pond: expected three fish anchors"):
		for i in 3:
			var position: Vector3 = pond.WATER_SLOTS[i] + Vector3.UP * 0.135
			_anchor(pond.fish_models[i], "ca-ro-dong", position, Basis(Vector3.UP, -0.31))
	kitchen.free()
	garden.free()
	pond.free()
	print("IMPORTED_MODELS: %d/%d checks, %d source GLB bytes" % [checks - failures, checks, total])
	quit(1 if failures else 0)
