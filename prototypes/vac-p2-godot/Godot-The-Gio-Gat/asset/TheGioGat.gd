@tool
extends Node2D
## Visual only. Accept a marker already derived from engine, not a timer.

@export_enum("empty", "growing", "ready") var marker: String = "empty":
	set(value):
		marker = value
		if is_node_ready():
			_update_visual()

func _ready() -> void:
	_update_visual()

func _update_visual() -> void:
	$DangLon.visible = marker == "growing"
	$DenGio.visible = marker == "ready"
	visible = $DangLon.visible or $DenGio.visible
