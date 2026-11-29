extends "res://animal_slot.gd"

const FOAM := preload("res://asset/bot_ca_noi.svg")
const FRAME_COUNT := 5
@onready var foam: Sprite2D = $Foam

func _ready() -> void:
	foam.texture = FOAM
	foam.hframes = FRAME_COUNT
	foam.position = Vector2(FISH_TRAVEL * 0.5,FISH_SURFACE)
	foam.z_index = 2
	foam.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	foam.hide()

func render(stage: int, watered: bool, is_selected: bool, source_frames: Array) -> void:
	super.render(stage, watered, is_selected, source_frames)
	_update_foam()

func _process(delta: float) -> void:
	super._process(delta)
	_update_foam()

func _update_foam() -> void:
	var show_foam := occupied and aquatic and motion == "SURFACE" and animal.visible and animal.modulate.a > 0.01
	foam.visible = show_foam
	if show_foam:
		foam.frame = mini(floori(FRAME_COUNT * clampf(elapsed / duration, 0.0, 1.0)),FRAME_COUNT-1)
