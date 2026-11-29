extends AnimatedSprite2D
## Listen only to a matching visual event from the fixture/display caller, not a gameplay action.
func _ready() -> void:
	animation_finished.connect(hide)

func play_for(events: Variant, tile_id: Variant) -> bool:
	if is_playing() or not events is Array or not tile_id is String or tile_id.strip_edges().is_empty():
		return false
	for evt in events:
		if evt is Dictionary and evt.get("kind") is String and evt.kind == "golden" and evt.get("tileId") is String and evt.tileId == tile_id:
			show()
			set_frame_and_progress(0, 0.0)
			play("burst")
			return true
	return false
