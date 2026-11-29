extends Node2D

const GRAIN := preload("res://asset/hat_lua.svg")
const FPS := 12.0
const TICKS := 8
const LIFT := [0,-4,-8,-10,-10,-8,-5,-1]
var phase := 0
var elapsed := 0.0
var active := false

func _ready() -> void:
	set_process(false)

func trigger() -> void:
	if active:
		return
	active = true
	phase = 0
	elapsed = 0.0
	set_process(true)
	queue_redraw()

func _process(delta: float) -> void:
	advance(delta)

func advance(delta: float) -> void:
	if not active or not is_finite(delta) or delta < 0.0:
		return
	elapsed += delta
	var tick := floori((elapsed+.000001)*FPS)
	if tick >= TICKS:
		active = false
		set_process(false)
	else:
		phase = tick
	queue_redraw()

func points(tick: int) -> Array[Vector2i]:
	if tick < 0 or tick >= TICKS:
		return []
	var h: int = LIFT[tick]
	var spread := mini(tick,4)
	var coords: Array[Vector2i]=[Vector2i(-5-spread,h),Vector2i(2,h-5),Vector2i(8+spread,h+1)]
	if tick == 7:
		return [coords[0],coords[2]]
	return coords

func _draw() -> void:
	if active:
		for pt:Vector2i in points(phase):
			draw_texture(GRAIN,Vector2(pt)-Vector2(3,3))
