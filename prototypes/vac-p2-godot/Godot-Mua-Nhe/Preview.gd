extends Node2D

func _ready() -> void:
	$Toggle.pressed.connect(_toggle)

func _toggle() -> void:
	$On/Mua.enabled = not $On/Mua.enabled
	$Toggle.text = "Tắt mưa thử" if $On/Mua.enabled else "Bật mưa thử"
