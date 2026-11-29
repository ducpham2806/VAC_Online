extends Node2D

func _ready() -> void:
	_label("VAC ONLINE   /   GỢN MẶT AO", 26, 24)
	_label("AR-30 · ba cụm gợn lệch pha, không tác động cá hoặc mùa.", 59, 15)
	var toggle := $Motion as CheckButton
	toggle.toggled.connect($Pond.set_reduced_motion)
	_label("Giữ nguyên đường bờ gốc; gợn là lớp thử độc lập.", 490, 14)

func _label(message: String, top: int, size: int) -> void:
	var label := Label.new()
	label.text = message
	label.position = Vector2(28,top)
	label.add_theme_font_size_override("font_size",size)
	add_child(label)
