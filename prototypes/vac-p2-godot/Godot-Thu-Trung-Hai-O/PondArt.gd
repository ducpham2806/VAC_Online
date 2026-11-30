extends "res://CoopArt.gd"

const WATER_SLOTS := [Vector3(-2.85, 0.19, 0.9), Vector3(0, 0.19, 0.9), Vector3(2.85, 0.19, 0.9)]
const WATER := Color("#407d75")
const BANK := Color("#9a8b59")
const REED := Color("#718348")
var fish_models: Array[Node3D] = []
var ripples: Array[Node3D] = []

func _light() -> void:
	super._light()
	camera.size = 11.25
	camera.v_offset = -1.21

func _yard() -> void:
	_piece(self, "box", Vector3(0, -0.38, 0), Vector3(9.8, 0.64, 6.4), CLAY.darkened(0.28))
	_piece(self, "box", Vector3(0, -0.025, 0), Vector3(9.8, 0.14, 6.4), BANK)
	_piece(self, "edge", Vector3(0, 0.08, 0.06), Vector3(9.0, 0.16, 5.14), Color("#b39e74"))
	_piece(self, "edge", Vector3(0, 0.154, 0.06), Vector3(8.66, 0.065, 4.85), WATER)
	_piece(self, "edge", Vector3(0, 0.19, 0.06), Vector3(7.85, 0.007, 4.15), WATER.darkened(0.16))
	for rock in 18:
		var angle := (rock + 0.25) * TAU / 18.0
		var at := Vector3(cos(angle) * 4.28, 0.22, sin(angle) * 2.35 + 0.06)
		var amount := 0.86 + (rock % 3) * 0.16
		_piece(self, "round", at, Vector3(0.64, 0.37, 0.52) * amount,
			Color("#a3997b").lightened((rock % 3) * 0.055), Vector3(0.11, angle, 0.22))
	for row in [Vector3(-2.42, 0.21, -1.27), Vector3(-1.82, 0.21, -1.53), Vector3(1.42, 0.21, -1.2), Vector3(1.97, 0.21, -1.51)]:
		_piece(self, "post", row, Vector3(0.61, 0.028, 0.52), REED)
		for petal in 5:
			var angle := petal * TAU / 5.0
			_piece(self, "round", row + Vector3(cos(angle) * 0.10, 0.105, sin(angle) * 0.10),
				Vector3(0.087, 0.126, 0.17), Color("#ce838e"), Vector3(0.45, angle, 0))
		_piece(self, "round", row + Vector3.UP * 0.13, Vector3(0.11, 0.10, 0.11), STRAW)
	for board in 7:
		_piece(self, "box", Vector3(-0.72 + board * 0.24, 0.27, -1.97), Vector3(0.22, 0.13, 1.38),
			BAMBOO.lightened((board % 3) * 0.06))
	for x in [-0.67, 0.67]:
		_piece(self, "post", Vector3(x, 0.28, -1.40), Vector3(0.14, 0.46, 0.14), TIMBER)
	for at in [Vector3(-3.30, 0.15, -2.06), Vector3(3.1, 0.15, -2.03), Vector3(4.14, 0.15, 1.64)]:
		for side in [-1, 0, 1]:
			_piece(self, "cone", at + Vector3(side * 0.13, 0.29, 0), Vector3(0.09, 0.61, 0.09),
				REED.darkened(0.18), Vector3(0.1, 0, side * 0.31))

func _build_slots() -> void:
	for slot in WATER_SLOTS.size():
		var anchor := _group(self, WATER_SLOTS[slot])
		_piece(anchor, "braid", Vector3.UP * 0.022, Vector3(1.78, 0.018, 1.18), WATER.lightened(0.14))
		var ripple := _group(anchor, Vector3.UP * 0.047)
		_piece(ripple, "braid", Vector3.ZERO, Vector3(1.42, 0.025, 0.90), Color("#aad0ad"))
		ripples.append(ripple)
		var fish := _group(anchor, Vector3.UP * 0.135)
		fish.rotation.y = -0.31
		var scales := Color("#9c9a52") if slot == 0 else Color("#85924f")
		_piece(fish, "round", Vector3(0, 0, 0), Vector3(0.83, 0.18, 0.38), scales)
		_piece(fish, "round", Vector3(-0.48, 0.01, 0.015), Vector3(0.26, 0.052, 0.28),
			scales.darkened(0.21), Vector3(0, 0, -0.25))
		_piece(fish, "round", Vector3(-0.045, 0.062, -0.065), Vector3(0.36, 0.16, 0.14),
			scales.darkened(0.16), Vector3(0.32, 0, 0.1))
		_piece(fish, "round", Vector3(0.29, 0.055, 0.104), Vector3(0.08, 0.065, 0.065), TIMBER.darkened(0.43))
		fish_models.append(fish)

func show_board(board: Array) -> void:
	for slot in WATER_SLOTS.size():
		fish_models[slot].visible = not board.is_empty() and board[slot].stocked
		ripples[slot].visible = fish_models[slot].visible and board[slot].mature

func project_slot(slot: int, offset: Vector3) -> Vector2:
	return camera.unproject_position(WATER_SLOTS[slot] + offset)
