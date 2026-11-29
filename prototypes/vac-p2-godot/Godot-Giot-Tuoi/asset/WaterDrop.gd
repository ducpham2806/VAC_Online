extends Node2D
const TOTAL := 10
const FPS := 12.0
const LENGTH := TOTAL / FPS
const OFFSETS := [-18, -15, -12, -9, -3, -3, -3, -3, -3, -3]
var frame_id := 0:
	set(value):
		frame_id = value
		$Drop.frame = value
		$Drop.position = Vector2(0, OFFSETS[value])

@onready var player: AnimationPlayer = $Player

func _ready() -> void:
	var clip := Animation.new()
	clip.length = LENGTH
	clip.loop_mode = Animation.LOOP_NONE
	var track := clip.add_track(Animation.TYPE_VALUE)
	clip.track_set_path(track, NodePath(".:frame_id"))
	clip.value_track_set_update_mode(track, Animation.UPDATE_DISCRETE)
	for i in range(TOTAL):
		clip.track_insert_key(track, i / FPS, i)
	var bank := AnimationLibrary.new()
	bank.add_animation(&"tuoi", clip)
	player.add_animation_library(&"", bank)
	player.animation_finished.connect(_finish)
	visible = false

func start_visual() -> void:
	if player.is_playing():
		return
	frame_id = 0
	show()
	player.play(&"tuoi")
	player.advance(0.0)

func _finish(name: StringName) -> void:
	if name == &"tuoi":
		hide()
