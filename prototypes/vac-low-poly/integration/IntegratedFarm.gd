extends Node

const FARM := preload("../farm.tscn")
const INVENTORY := preload("./Inventory.tscn")
const WORK := preload("./WorkBoard.tscn")

@export var coop_scene: PackedScene
@export var pond_scene: PackedScene
@export var garden_scene: PackedScene
@export var htx_scene: PackedScene
@export var kitchen_scene: PackedScene
var inventory_view: CanvasLayer
var work_view: CanvasLayer
var farm_view: Node3D
var room_view: Node2D
var room_index := 0
var room_canvas_size: Vector2i

func _ready() -> void:
	room_canvas_size = get_window().content_scale_size
	_show_farm()

func _show_farm() -> void:
	var returned_from_room := room_view != null
	if returned_from_room:
		remove_child(room_view)
		room_view.queue_free()
		room_view = null
	get_window().content_scale_size = Vector2i.ZERO
	var farm = FARM.instantiate()
	farm.show_inventory = true
	farm.room_requested.connect(_show_room, CONNECT_DEFERRED)
	farm.inventory_requested.connect(_open_inventory, CONNECT_DEFERRED)
	farm.work_requested.connect(_open_work, CONNECT_DEFERRED)
	farm_view = farm
	add_child(farm)
	if returned_from_room:
		farm._select_region(room_index)

func _show_room(index: int) -> void:
	if room_view != null or inventory_view != null or work_view != null:
		return
	remove_child(farm_view)
	farm_view.queue_free()
	farm_view = null
	get_window().content_scale_size = room_canvas_size
	room_index = index
	var scene: PackedScene = [garden_scene, pond_scene, coop_scene, htx_scene, kitchen_scene][index]
	var view = scene.instantiate()
	view.show_farm_return = true
	view.farm_requested.connect(_show_farm, CONNECT_DEFERRED)
	room_view = view
	add_child(view)


func _open_inventory() -> void:
	if inventory_view != null or work_view != null or farm_view == null:
		return
	farm_view.process_mode = Node.PROCESS_MODE_DISABLED
	var inventory = INVENTORY.instantiate()
	inventory.dismissed.connect(_close_inventory, CONNECT_DEFERRED)
	inventory_view = inventory
	add_child(inventory)

func _close_inventory() -> void:
	if inventory_view == null:
		return
	remove_child(inventory_view)
	inventory_view.queue_free()
	inventory_view = null
	farm_view.process_mode = Node.PROCESS_MODE_INHERIT
	farm_view.inventory_button.grab_focus()


func _open_work() -> void:
	if farm_view == null or inventory_view != null or work_view != null:
		return
	farm_view.process_mode = Node.PROCESS_MODE_DISABLED
	var work = WORK.instantiate()
	work.dismissed.connect(_close_work, CONNECT_DEFERRED)
	work_view = work
	add_child(work)

func _close_work() -> void:
	if work_view == null:
		return
	remove_child(work_view)
	work_view.queue_free()
	work_view = null
	farm_view.process_mode = Node.PROCESS_MODE_INHERIT
	farm_view.work_button.grab_focus()
