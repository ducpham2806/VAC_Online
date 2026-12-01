extends "res://CoopArt.gd"

const CLAY_POT := preload("res://asset/noi-dat.glb")
const RICE_BOWL := preload("res://asset/bat-com.glb")

var steam: Node3D
var bowl: Node3D

func _light() -> void:
	super._light()
	camera.size = 8.55
	camera.h_offset = 3.20
	camera.v_offset = -0.30

func _build_slots() -> void:
	pass

func _yard() -> void:
	var oven := Color("#a3543f")
	_piece(self, "box", Vector3(0, -0.35, 0), Vector3(5.7, 0.65, 4.6), CLAY.darkened(0.23))
	_piece(self, "box", Vector3(0, 0.02, 0), Vector3(5.7, 0.10, 4.6), Color("#ae9563"))
	for x in [-2.2, 2.2]:
		_piece(self, "box", Vector3(x, 1.0, -1.4), Vector3(0.17, 1.9, 0.17), TIMBER)
	_piece(self, "box", Vector3(0, 1.93, -1.42), Vector3(4.7, 0.21, 0.24), TIMBER)
	_piece(self, "box", Vector3(0, 2.10, -1.59), Vector3(4.92, 0.13, 1.36), CLAY, Vector3(0.2, 0, 0))
	for tile in 11:
		var x := (tile - 5) * 0.43
		_piece(self, "post", Vector3(x, 2.173, -1.59), Vector3(0.069, 1.29, 0.069),
			CLAY.lightened((tile % 3) * 0.04), Vector3(PI * 0.5 + 0.2, 0, 0))
	_piece(self, "box", Vector3(-0.44, 0.17, 0.25), Vector3(2.8, 0.24, 1.92), oven.darkened(0.21))
	_piece(self, "edge", Vector3(-0.43, 0.49, 0.23), Vector3(2.02, 0.55, 1.62), oven)
	_piece(self, "box", Vector3(-0.43, 0.46, 0.99), Vector3(0.70, 0.36, 0.09), TIMBER.darkened(0.50))
	for log_index in 3:
		var x := -0.52 + log_index * 0.11
		_piece(self, "post", Vector3(x, 0.37, 1.0), Vector3(0.10, 0.48, 0.10), BAMBOO, Vector3(PI * 0.5, 0, 0))
	var pot := CLAY_POT.instantiate() as Node3D
	pot.name = "NoiDat"
	pot.position = Vector3(-0.43, 0.765, 0.28)
	add_child(pot)
	for x in [1.04, 2.22]:
		_piece(self, "box", Vector3(x, 0.54, 0.20), Vector3(0.14, 0.95, 0.65), TIMBER)
	_piece(self, "box", Vector3(1.63, 1.04, 0.23), Vector3(1.52, 0.16, 0.93), BAMBOO)
	_piece(self, "round", Vector3(2.1, 0.35, -0.81), Vector3(0.49, 0.58, 0.47), oven)
	steam = _group(self, Vector3(-0.43, 1.72, 0.28))
	for index in 3:
		var size := 0.36 + 0.13 * index
		_piece(steam, "round", Vector3(index * 0.16, index * 0.32, 0), Vector3(size, 0.29, size), Color("#f5e8d3"))
	bowl = RICE_BOWL.instantiate() as Node3D
	bowl.name = "BatCom"
	bowl.position = Vector3(1.59, 1.12, 0.24)
	add_child(bowl)

func show_state(state: String) -> void:
	steam.visible = state == "cooking"
	bowl.visible = state == "ready"
