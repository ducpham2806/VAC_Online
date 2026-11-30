extends Node

const FARM := preload("../farm.tscn")

@export var coop_scene: PackedScene
var farm_view: Node3D
var coop_view: Node2D
var coop_canvas_size: Vector2i

func _ready() -> void:
	coop_canvas_size = get_window().content_scale_size
	_show_farm()

func _show_farm() -> void:
	var returned_from_coop := coop_view != null
	if returned_from_coop:
		remove_child(coop_view)
		coop_view.queue_free()
		coop_view = null
	get_window().content_scale_size = Vector2i.ZERO
	var farm = FARM.instantiate()
	farm.coop_requested.connect(_show_coop, CONNECT_DEFERRED)
	farm_view = farm
	add_child(farm)
	if returned_from_coop:
		farm._select_region(2)

func _show_coop() -> void:
	if coop_view != null:
		return
	remove_child(farm_view)
	farm_view.queue_free()
	farm_view = null
	get_window().content_scale_size = coop_canvas_size
	var coop = coop_scene.instantiate()
	coop.show_farm_return = true
	coop.farm_requested.connect(_show_farm, CONNECT_DEFERRED)
	coop_view = coop
	add_child(coop)
