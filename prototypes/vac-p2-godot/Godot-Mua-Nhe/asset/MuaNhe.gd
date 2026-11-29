extends Node2D
## AR-31 render-only proof. No weather clock, farm state, input or network.
const DROP: Texture2D = preload("res://asset/mua_nhe_2x12.svg")
const STEP := 1.0 / 12.0
const LOOP_STEPS := 24
const POOL := 18
const SIZE := Vector2i(160, 96)
const ALPHA := 0.63
var phase := 0
var _carry := 0.0
@export var enabled := true:
	set(value):
		enabled = value
		visible = value
		set_process(value)
		queue_redraw()

func _ready() -> void:
	visible = enabled
	set_process(enabled)

func _process(delta: float) -> void:
	advance(delta)

func advance(delta: float) -> void:
	if not enabled or not is_finite(delta) or delta <= 0.0:
		return
	var total := fposmod(_carry + fposmod(delta,STEP*LOOP_STEPS),STEP*LOOP_STEPS)
	var frames := floori((total + 0.000000001) / STEP)
	_carry = maxf(0.0,total-frames*STEP)
	if frames == 0:
		return
	phase = posmod(phase+frames,LOOP_STEPS)
	queue_redraw()

func drop_at(index: int) -> Vector2:
	# Integer motion; after 24 steps y advanced by 72, preserving a seamless loop.
	return Vector2(4+posmod(index*59+13,151),posmod(index*37+phase*3,72)+6)

func _draw() -> void:
	if not enabled:
		return
	for i in range(POOL):
		draw_texture(DROP,drop_at(i),Color(1,1,1,ALPHA))
