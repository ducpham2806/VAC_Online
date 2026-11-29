extends Node2D
## Ambient visual-only AR-31 node. No day/night logic or gameplay effect.
const LIGHT: Texture2D = preload("res://asset/dom_dom_8x8.svg")
const STEP := 1.0/12.0
const CYCLE := 48
const COUNT := 9
const ANCHORS := [Vector2i(18,24),Vector2i(51,15),Vector2i(109,20),Vector2i(138,46),Vector2i(96,81),Vector2i(43,68),Vector2i(13,91),Vector2i(124,96),Vector2i(73,48)]
const SIZE := Vector2i(160,112)
const MIN_LIGHT := 0.18
const LIGHT_RANGE := 0.57
var phase := 0
var _remainder := 0.0
@export var enabled := true:
	set(value):
		enabled = value
		visible = value
		set_process(value)
		queue_redraw()

func _ready() -> void:
	visible = enabled
	set_process(enabled)

func advance(delta: float) -> void:
	if not enabled or not is_finite(delta) or delta<=0:
		return
	var total:=fposmod(_remainder+fposmod(delta,STEP*CYCLE),STEP*CYCLE)
	var ticks:=floori((total+0.000000001)/STEP)
	_remainder=maxf(0.0,total-ticks*STEP)
	if ticks>0:
		phase=posmod(phase+ticks,CYCLE)
		queue_redraw()

func _process(delta: float) -> void:
	advance(delta)

func light_at(i: int) -> Dictionary:
	var angle:=TAU*float(phase)/CYCLE
	var offset:=float(i)*1.27
	var anchor: Vector2i = ANCHORS[i]
	var x:=anchor.x+roundi(5.0*sin(angle+offset))
	var y:=anchor.y+roundi(4.0*cos(angle-offset))
	var pulse:=MIN_LIGHT+LIGHT_RANGE*(0.5+0.5*sin(angle+offset))
	return {"point":Vector2(x,y), "alpha":pulse}

func _draw() -> void:
	if not enabled:
		return
	for i in range(COUNT):
		var light:=light_at(i)
		draw_texture(LIGHT,light.point,Color(1.0,1.0,1.0,light.alpha))
