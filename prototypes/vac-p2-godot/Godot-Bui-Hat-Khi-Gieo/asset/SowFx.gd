extends Node2D

const SEED:=preload("res://asset/seed.svg")
const DUST:=preload("res://asset/dust.svg")
const FPS:=12.0
const TICKS:=8
const FALL:=[-16,-12,-7,-2]
const LIFT:=[0,-3,-5,-6,-5,-2]
var phase:=0
var elapsed:=0.0
var active:=false

func _ready()->void:
	set_process(false)

func trigger()->void:
	if active:
		return
	active=true
	phase=0
	elapsed=0.0
	set_process(true)
	queue_redraw()

func _process(delta:float)->void:
	advance(delta)

func advance(delta:float)->void:
	if not active or not is_finite(delta) or delta<0.0:
		return
	elapsed+=delta
	var tick:=floori((elapsed+0.000001)*FPS)
	if tick>=TICKS:
		active=false
		set_process(false)
	else:
		phase=tick
	queue_redraw()

func points(tick:int)->Array[Vector3i]:
	var values:Array[Vector3i]=[]
	if tick<0 or tick>=TICKS:
		return values
	if tick<4:
		var y:int=FALL[tick]
		values.append(Vector3i(-2,y,0))
		if tick<3:
			values.append(Vector3i(5,y-2,0))
	if tick>=2:
		var y:int=LIFT[tick-2]
		var spread:=mini(tick,6)
		values.append(Vector3i(-3-spread,y,1))
		if tick<7:
			values.append(Vector3i(4+spread,y-1,1))
		if tick<6:
			values.append(Vector3i(1,y-4,1))
	return values

func _draw()->void:
	if active:
		for pos in points(phase):
			draw_texture(SEED if pos.z==0 else DUST,Vector2(pos.x-2,pos.y-2))
