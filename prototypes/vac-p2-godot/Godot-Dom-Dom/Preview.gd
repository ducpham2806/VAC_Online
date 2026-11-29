extends Node2D

func _ready() -> void:
	$Toggle.pressed.connect(_toggle)

func _toggle() -> void:
	$Landscape/DomDom.enabled = not $Landscape/DomDom.enabled
	$Toggle.text = "Tắt đom đóm thử" if $Landscape/DomDom.enabled else "Bật đom đóm thử"
