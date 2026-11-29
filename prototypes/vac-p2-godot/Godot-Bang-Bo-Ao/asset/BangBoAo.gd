@tool
extends Node2D
## Chỉ hiển thị. Không đọc điều kiện trò chơi; người dựng cảnh chọn mẫu.

@export var du_bun: bool = false:
	set(value):
		du_bun = value
		if is_node_ready():
			_update_art()

func _ready() -> void:
	_update_art()

func _update_art() -> void:
	$Cho.visible = not du_bun
	$Du.visible = du_bun
