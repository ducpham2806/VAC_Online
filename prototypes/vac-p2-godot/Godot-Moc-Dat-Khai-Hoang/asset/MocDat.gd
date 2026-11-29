@tool
extends Node2D
## Visual only: never executes or offers to reclaim a region.

@export_enum("unknown", "locked", "open") var marker: String = "unknown":
	set(value):
		marker = value
		if is_node_ready():
			_update_visual()

func _ready() -> void:
	_update_visual()

func _update_visual() -> void:
	$DatHoang.visible = marker == "locked"
	$RuongMo.visible = marker == "open"
	visible = $DatHoang.visible or $RuongMo.visible
