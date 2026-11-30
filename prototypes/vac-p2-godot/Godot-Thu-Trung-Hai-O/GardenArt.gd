extends "res://CoopArt.gd"

const RICE_PLOTS := [Vector3(-2.13, 0.20, 0.28), Vector3(2.13, 0.20, 0.28)]
const SOIL := Color("#855039")
const GRASS := Color("#8d985a")
const SEEDLING := Color("#698640")
const RIPE_LEAF := Color("#939a48")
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
		var green := _group(plot, Vector3.UP * 0.10)
		var ripe := _group(plot, Vector3.UP * 0.10)
		for column in 5:
			for row in 5:
				var root := Vector3((column - 2) * 0.61, 0, (row - 2) * 0.68)
				_stalk(green, root, false)
				_stalk(ripe, root, true)
		green_stalks.append(green)
		gold_stalks.append(ripe)

func _stalk(group: Node3D, at: Vector3, ripe: bool) -> void:
	var height := 0.43 if ripe else 0.29
	var leaf := RIPE_LEAF if ripe else SEEDLING
	for angle in [-0.44, 0.27]:
		_piece(group, "cone", at + Vector3(angle * 0.19, height * 0.40, 0), Vector3(0.082, height, 0.075),
			leaf, Vector3(0.10, 0, angle))
	if ripe:
		_piece(group, "round", at + Vector3(0.055, 0.39, 0.018), Vector3(0.105, 0.20, 0.091),
			Color("#ddad4f"), Vector3(0.14, 0.0, -0.47))

func show_board(board: Array) -> void:
	for slot in RICE_PLOTS.size():
		var stocked: bool = not board.is_empty() and board[slot].stocked
		gold_stalks[slot].visible = stocked and board[slot].mature
		green_stalks[slot].visible = stocked and not board[slot].mature

func project_slot(slot: int, offset: Vector3) -> Vector2:
	return camera.unproject_position(RICE_PLOTS[slot] + offset)
