extends "res://CoopArt.gd"

const RICE_PLOTS := [Vector3(-2.13, 0.20, 0.28), Vector3(2.13, 0.20, 0.28)]
const SOIL := Color("#855039")
const GRASS := Color("#8d985a")
const GROWING_RICE := preload("res://asset/lua-dang-lon.glb")
const RIPE_RICE := preload("res://asset/lua-chin.glb")
const CROPS := {
	"CROP_03": preload("res://art/waxy_corn.glb"),
	"CROP_05": preload("res://art/mustard_greens.glb"),
}
var leaves := preload("res://LeafPatch.gd").new()
var beds: Array[Node3D] = []
var plots: Array[Node3D] = []
var green_stalks: Array[Node3D] = []
var gold_stalks: Array[Node3D] = []

func _light() -> void:
	super._light()
	camera.size = 11.10
	camera.v_offset = -1.07

func _yard() -> void:
	_piece(self, "box", Vector3(0, -0.37, 0), Vector3(9.3, 0.64, 6.6), CLAY.darkened(0.30))
	_piece(self, "box", Vector3(0, -0.025, 0), Vector3(9.3, 0.15, 6.6), GRASS)
	_piece(self, "box", Vector3(0, 0.059, -2.45), Vector3(8.9, 0.025, 0.96), Color("#d2ad77"))
	_piece(self, "box", Vector3(0, 0.059, 0.28), Vector3(0.36, 0.025, 4.0), Color("#c29d66"))
	_piece(self, "box", Vector3(0, 0.056, 2.59), Vector3(8.6, 0.023, 0.35), Color("#699187"))
	for index in 12:
		var x := -3.96 + index * 0.72
		_piece(self, "post", Vector3(x, 0.33, -2.92), Vector3(0.11, 0.62, 0.11), TIMBER)
	_piece(self, "box", Vector3(0, 0.39, -2.92), Vector3(8.05, 0.075, 0.078), BAMBOO)
	_piece(self, "box", Vector3(0, 0.54, -2.92), Vector3(8.05, 0.075, 0.078), BAMBOO)
	for index in 3:
		_piece(self, "box", Vector3(-0.20 + index * 0.20, 0.088, 2.58), Vector3(0.16, 0.06, 0.52),
			BAMBOO.lightened(index * 0.045))
	for anchor in [Vector3(-4.28, 0.14, -1.90), Vector3(4.20, 0.14, 1.99)]:
		for side in [-1, 1]:
			_piece(self, "cone", anchor + Vector3(side * 0.12, 0.16, 0), Vector3(0.15, 0.44, 0.12),
				GRASS.darkened(0.30), Vector3(0.12, 0.0, side * 0.38))
	_piece(self, "round", Vector3(-3.71, 0.25, -2.32), Vector3(0.36, 0.45, 0.36), CLAY)
	_piece(self, "post", Vector3(-3.71, 0.48, -2.32), Vector3(0.23, 0.12, 0.23), CLAY.lightened(0.10))

func _build_slots() -> void:
	for origin in RICE_PLOTS:
		var plot := _group(self, origin)
		_piece(plot, "box", Vector3(0, -0.05, 0), Vector3(3.56, 0.24, 3.71), SOIL)
		_piece(plot, "box", Vector3(0, 0.073, 0), Vector3(3.36, 0.024, 3.52), SOIL.lightened(0.105))
		for row in 5:
			var z := (row - 2) * 0.68
			_piece(plot, "box", Vector3(0, 0.09, z), Vector3(3.21, 0.024, 0.36),
				SOIL.lightened(0.16 + (row % 2) * 0.04))
		plots.append(plot)
		beds.append(_group(plot, Vector3.UP * 0.10))
		green_stalks.append(_mount_rice(plot, GROWING_RICE))
		gold_stalks.append(_mount_rice(plot, RIPE_RICE))

func _mount_rice(plot: Node3D, model: PackedScene) -> Node3D:
	var rice := model.instantiate() as Node3D
	rice.position = Vector3.UP * 0.10
	rice.visible = false
	plot.add_child(rice)
	return rice

func _show_crop(bed: Node3D, species: String, mature: bool) -> void:
	bed.visible = CROPS.has(species) or species in ["CROP_02", "CROP_04"]
	if not bed.visible:
		return
	# Keep a single patch per slot. Each plant shares the imported mesh.
	if bed.get_meta("species", "") != species:
		for child in bed.get_children():
			bed.remove_child(child)
			child.queue_free()
		bed.set_meta("species", species)
		for x in [-1, 0, 1]:
			for z in [-1, 0, 1]:
				var plant: Node3D = CROPS[species].instantiate() if CROPS.has(species) else leaves.plant(species)
				plant.position = Vector3(x, 0, z)
				plant.rotation.y = 0.4 * x + 0.7 * z
				bed.add_child(plant)
	var size := 1.10 if species == "CROP_03" else 1.65
	for plant in bed.get_children():
		plant.scale = Vector3.ONE * size * (1.0 if mature else 0.52)

func show_board(board: Array) -> void:
	for slot in RICE_PLOTS.size():
		var row: Dictionary = board[slot] if slot < board.size() else {}
		plots[slot].visible = not row.get("unused", false)
		var stocked: bool = row.get("stocked", false)
		var species: String = row.get("species", "CROP_01") if stocked else ""
		var mature: bool = row.get("mature", false)
		gold_stalks[slot].visible = species == "CROP_01" and mature
		green_stalks[slot].visible = species == "CROP_01" and not mature
		_show_crop(beds[slot], species, mature)

func project_slot(slot: int, offset: Vector3) -> Vector2:
	return camera.unproject_position(RICE_PLOTS[slot] + offset)
