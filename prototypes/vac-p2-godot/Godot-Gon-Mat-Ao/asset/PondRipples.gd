extends Node2D

const WATER := Color("#2E8B8D")
const GRASS := preload("res://pinned/tile_grass_xuan.png")
# The three rectangles reproduce unmodified exact estate_features.tscn Pond/Water.
const RECTS := [Rect2i(-80,-112,160,96), Rect2i(-72,-120,144,112), Rect2i(-64,-128,128,128)]
const ANCHORS := [Vector2i(-45,-92), Vector2i(5,-66), Vector2i(46,-36)]
const PHASE_OFFSETS := [0,7,15]
const PALETTE := [Color("#1D5F6E"), Color("#80DEEA"), Color("#CDEFF2")]
const STEP := 1.0/12.0
const CYCLE := 24
var elapsed := 0.0
var tick := 0
var reduced := false

func _process(delta: float) -> void:
	advance(delta)

func advance(delta: float) -> void:
	if reduced or delta <= 0.0 or not is_finite(delta):
		return
	elapsed = fposmod(elapsed + delta, STEP * CYCLE)
	tick = mini(floori((elapsed + 0.000001) / STEP), CYCLE - 1)
	queue_redraw()

func set_reduced_motion(value: bool) -> void:
	reduced = value
	set_process(not value)
	queue_redraw()

func trace(frame: int) -> Array[Vector3i]:
	var strokes: Array[Vector3i] = []
	for index in ANCHORS.size():
		var p: int = (frame + PHASE_OFFSETS[index]) % CYCLE
		var anchor: Vector2i = ANCHORS[index]
		var wave := mini(p, CYCLE - 1 - p)
		var row := floori(wave / 3.0)
		var extent := 4 + mini(floori(wave / 1.5), 7)
		var weight := 1 if p in range(4,18) else 0
		# Hold the deepest two linelets; bright upper edges grow then dissolve.
		for x in range(-extent,extent+1):
			if absi(x) > extent - 2:
				continue
			if (x < -1 or x > 2) and (absi(x) < extent - 3 or weight == 1):
				strokes.append(Vector3i(anchor.x+x, anchor.y+row, weight))
		var lower_half := maxi(extent-4,2)
		for x in range(-lower_half,lower_half+1):
			if x != 1:
				strokes.append(Vector3i(anchor.x+x+1, anchor.y+row+3,0))
		if p in range(6,13):
			for x in [-3,-2,3,4]:
				strokes.append(Vector3i(anchor.x+x, anchor.y+row-1,2))
	return strokes

func _draw() -> void:
	for y in range(4):
		for x in range(6):
			draw_texture(GRASS,Vector2(x*32-96,y*32-128),Color(0.66,0.72,0.50))
	for bounds: Rect2i in RECTS:
		draw_rect(Rect2(bounds),WATER)
	for item: Vector3i in trace(tick):
		draw_rect(Rect2(item.x,item.y,1,1),PALETTE[item.z])
