extends Node3D
## Art only. The walking cycle is measured in local world units. Pausing this
## node never changes the time at which a field or dish becomes ready.
const Details := preload("VillageDetail.gd")
const SKIN := Color("#ffb17b")
const HAIR := Color("#392332")
const COAT := Color("#c93323")
const CLOTH := Color("#323951")
const GOLD := Color("#ffbd40")
const BOOT := Color("#6d3827")
const CREAM := Color("#ffedca")
const LEG := 0.225
const STEP := 0.33
const WALK := 4.4
const STOP := 2.65
const HALF := WALK + STOP
const TRAVEL := 14.0 * STEP

var body := Node3D.new()
var head := Node3D.new()
var hat := Node3D.new()
var scarf := Node3D.new()
var eyes: Array[Node3D] = []
var thighs: Array[Node3D] = []
var shins: Array[Node3D] = []
var feet: Array[Node3D] = []
var arms: Array[Node3D] = []
var elbows: Array[Node3D] = []
var meshes: Dictionary
var paints := {}
var chore := ""
var can := Node3D.new()
var basket := Node3D.new()
var catch_mesh: MeshInstance3D
var droplets: Array[MeshInstance3D] = []

func _joint(parent: Node3D, at: Vector3) -> Node3D:
	var pivot := Node3D.new()
	pivot.position = at
	parent.add_child(pivot)
	return pivot

func _paint(shape: String, color: Color) -> Material:
	var key := shape+color.to_html()
	if not paints.has(key):
		paints[key] = Details.paint(color,Details.FINISHES.get(shape,7))
	return paints[key]

func _part(parent: Node3D, shape: String, at: Vector3, size: Vector3, color: Color, angle := Vector3.ZERO) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	part.mesh = meshes[shape]
	part.material_override = _paint(shape, color)
	part.transform = Transform3D(Basis.from_euler(angle).scaled_local(size),at)
	parent.add_child(part)
	return part

func build(shapes: Dictionary) -> void:
	meshes = shapes
	add_child(body)
	body.add_child(head)
	head.position = Vector3(0,.553,.018)
	_part(body,"facets",Vector3(0,.203,0),Vector3(.5,.501,.398),COAT)
	_part(body,"facets",Vector3(0,.056,0),Vector3(.456,.244,.375),CLOTH)
	_part(body,"prism",Vector3(0,.113,0),Vector3(.491,.072,.4),BOOT)
	_part(body,"tile",Vector3(0,.114,.205),Vector3(.106,.078,.024),GOLD)
	_part(body,"facets",Vector3(0,.378,.004),Vector3(.452,.132,.41),Color("#ffb029"))
	body.add_child(scarf)
	scarf.position = Vector3(-.149,.378,-.143)
	_part(scarf,"tile",Vector3(0,-.121,-.056),Vector3(.104,.259,.037),GOLD,Vector3(.47,0,-.27))
	for n in 2:
		_part(body,"facets",Vector3(.054,.204+n*.088,.199),Vector3.ONE*.035,CREAM)
	_face()
	for side in [-1,1]:
		_arm(side)
		_leg(side)
	_build_tools()
	_work_pose(0, 0)
	pose(0.0)

func _build_tools() -> void:
	add_child(can)
	add_child(basket)
	var teal := Color("#2199ad")
	_part(can, "prism", Vector3.ZERO, Vector3(.35,.31,.35), teal)
	_part(can, "prism", Vector3.UP*.145, Vector3(.39,.04,.39), CREAM)
	_part(can, "prism", Vector3(0,.045,.23), Vector3(.085,.37,.085), teal, Vector3(1.15,0,0))
	_part(can, "facets", Vector3(0,.12,.4), Vector3(.147,.147,.095), GOLD)
	_part(basket, "prism", Vector3.ZERO, Vector3(.43,.18,.43), BOOT)
	_part(basket, "prism", Vector3.UP*.094, Vector3(.46,.04,.46), GOLD)
	catch_mesh = _part(basket, "facets", Vector3.UP*.16, Vector3(.15,.21,.15), CREAM)
	for n in 5:
		droplets.append(_part(self, "facets", Vector3.ZERO, Vector3.ONE*.055, Color("#76edff")))

func _work_pose(amount: float, phase: float) -> void:
	var active := amount > .01
	can.visible = active and chore == "water"
	basket.visible = active and chore in ["egg", "fish", "harvest"]
	for n in droplets.size():
		var drop := droplets[n]
		drop.visible = active and chore in ["water", "plant"]
		if drop.visible:
			var t := fposmod(phase * 3 + n * .2, 1.0)
			var water := chore == "water"
			drop.position = Vector3((n-2)*.065, .06 + (.47 if water else .64)*(1-t*t), (.76 if water else .38)+t*.31)
			drop.scale = Vector3(.047,.09,.047) if water else Vector3.ONE*.066
			drop.material_override = _paint("facets", Color("#76edff") if water else GOLD)
	if not active:
		return
	var sweep := sin(phase * TAU)
	match chore:
		"plant", "release":
			body.rotation.y = sweep * .39
			arms[1].rotation.z += amount * (.65 + .55 * sweep)
			arms[0].rotation.x = -.78 * amount
		"water":
			can.position = Vector3(0, .64 - .11*amount, .49)
			can.rotation.x = .64 * amount
			body.rotation.x *= .47
		"egg", "fish", "harvest":
			var fish := chore == "fish"
			var egg := chore == "egg"
			var lift := smoothstep(.43, .83, phase)
			basket.position = Vector3(.13*sweep, .32 + .41*lift, .58 - .21*lift)
			catch_mesh.visible = phase > .45
			catch_mesh.scale = Vector3(.42,.15,.16) if fish else (Vector3(.16,.22,.16) if egg else Vector3(.32,.26,.26))
			var tint := Color("#76edff") if fish else (CREAM if egg else GOLD)
			catch_mesh.material_override = _paint("facets", tint)
			body.rotation.x = amount * (.68 - .91 * lift if fish else .73 - .52*lift)
			if not egg and not fish:
				body.rotation.y = sweep * .52
				arms[1].rotation.z += .68 * sweep

func _face() -> void:
	_part(head,"facets",Vector3.ZERO,Vector3(.558,.522,.516),SKIN)
	_part(head,"facets",Vector3(0,.024,-.076),Vector3(.604,.557,.474),HAIR)
	_part(head,"facets",Vector3(0,-.036,.249),Vector3(.075,.058,.063),Color("#f69560"))
	_part(head,"facets",Vector3(0,-.104,.232),Vector3(.097,.034,.022),Color("#852e2b"))
	for side in [-1,1]:
		var eye := _joint(head,Vector3(side*.107,.019,.232))
		eyes.append(eye)
		_part(eye,"facets",Vector3.ZERO,Vector3(.056,.088,.045),HAIR)
		_part(eye,"facets",Vector3(.008,.018,.021),Vector3.ONE*.019,Color.WHITE)
		_part(head,"facets",Vector3(side*.112,.09,.218),Vector3(.107,.026,.034),HAIR,Vector3(0,0,-side*.15))
		_part(head,"facets",Vector3(side*.16,-.054,.2),Vector3(.089,.045,.022),Color("#ef7859"),Vector3(0,side*.62,0))
		_part(head,"facets",Vector3(side*.269,-.025,0),Vector3(.104,.14,.109),SKIN)
		_part(head,"facets",Vector3(side*.224,.102,.119),Vector3(.115,.22,.138),HAIR,Vector3(0,0,side*.4))
	head.add_child(hat)
	hat.position = Vector3(0,.166,-.042)
	_part(hat,"straw",Vector3.UP*.178,Vector3(.985,.369,.985),Color("#e8a73c"))
	_part(hat,"prism",Vector3.ZERO,Vector3(.993,.036,.993),Color("#9a4a24"))
	_part(hat,"prism",Vector3.UP*.027,Vector3(.954,.028,.954),Color("#ffce5a"))
	_part(hat,"prism",Vector3.UP*.223,Vector3(.413,.046,.413),Color("#b8381d"))
	_part(hat,"facets",Vector3.UP*.355,Vector3(.11,.074,.11),BOOT)

func _arm(side: int) -> void:
	var arm := _joint(body,Vector3(side*.229,.319,0))
	var elbow := _joint(arm,Vector3(0,-.202,0))
	arms.append(arm)
	elbows.append(elbow)
	_part(arm,"facets",Vector3(0,-.081,0),Vector3(.205,.282,.222),COAT)
	_part(arm,"prism",Vector3(0,-.165,0),Vector3(.189,.062,.196),Color("#ee6341"))
	_part(elbow,"facets",Vector3(0,-.059,0),Vector3(.141,.204,.157),SKIN)
	_part(elbow,"facets",Vector3(0,-.157,0),Vector3(.157,.165,.178),SKIN)
	_part(elbow,"facets",Vector3(-side*.064,-.143,.052),Vector3(.078,.089,.079),SKIN)

func _leg(side: int) -> void:
	var thigh := _joint(self,Vector3(side*.112,0,0))
	var shin := _joint(thigh,Vector3.DOWN*LEG)
	var foot := _joint(shin,Vector3.DOWN*LEG)
	thighs.append(thigh)
	shins.append(shin)
	feet.append(foot)
	_part(thigh,"facets",Vector3.DOWN*.111,Vector3(.215,.316,.21),CLOTH)
	_part(shin,"facets",Vector3.DOWN*.09,Vector3(.186,.256,.198),CLOTH)
	_part(shin,"prism",Vector3.DOWN*.155,Vector3(.195,.149,.205),BOOT)
	_part(shin,"prism",Vector3.DOWN*.097,Vector3(.205,.035,.207),Color("#ae6435"))
	_part(foot,"tile",Vector3(0,-.012,.042),Vector3(.206,.141,.319),BOOT)
	_part(foot,"tile",Vector3(0,-.064,.043),Vector3(.213,.048,.329),HAIR)

func _step(k: int, cycle: float, moving: float) -> void:
	# Stance travels backwards at the speed of the root. Swing lifts the boot
	# and brings it forward. Solve two equal links to keep the sole on the path.
	var u := fposmod(cycle+k*.5,1.0)
	var swing := maxf(0.0,2*u-1.0)
	var z := .5 - 2*u if u < .5 else smoothstep(0,1,swing)-.5
	var lift := sin(PI*swing)*.135*moving
	var forward := z*STEP*moving
	var height := body.position.y-.087-lift
	var bend := acos(clampf(Vector2(height,forward).length()/(2*LEG),0,1))
	var lean := atan2(forward,height)
	thighs[k].position.y = body.position.y
	thighs[k].rotation.x = -lean-bend
	shins[k].rotation.x = 2*bend
	feet[k].rotation.x = lean-bend-.12*sin(TAU*swing)*moving

func pose(time: float) -> void:
	var t := fposmod(time+1.48,2*HALF)
	var back := t >= HALF
	var local := fmod(t,HALF)
	var moving := smoothstep(0,.32,local)*(1.0-smoothstep(WALK-.32,WALK,local))
	var progress := minf(1.0,local/WALK)
	var distance := TRAVEL*(progress-sin(TAU*progress)*.055)
	var cycle := distance/(STEP*2)
	var rest := local-WALK
	var turn := smoothstep(STOP-.86,STOP,rest)
	var wave := smoothstep(0,.38,rest)*(1-smoothstep(1.27,1.8,rest)) if not back else 0.0
	position = Vector3(.036*sin(TAU*cycle),.145,-1.75+(TRAVEL-distance if back else distance))
	rotation.y = PI*(1.0 if back else 0.0)+PI*turn+.29*wave
	_animate(time, cycle, moving, wave)

var route: Array[Vector3] = []
var directed := false
var stride := 0.0
var working := 0.0
var facing := 0.0

func go(at: Vector3, direction: float, task: bool) -> void:
	directed = true
	route.clear()
	# Follow the centre lane between rows, even when retargeted mid-walk.
	if absf(at.z - position.z) > .05:
		route.append(Vector3(0, .145, position.z))
		route.append(Vector3(0, .145, at.z))
	route.append(at)
	facing = direction
	working = 1.25 if task else 0.0

func abandon_task() -> void:
	working = 0
	route.clear()
	route.append(Vector3(0, .145, position.z))

func advance(time: float, delta: float) -> void:
	if not directed:
		pose(time)
		return
	var reach := 0.0
	var moving := 0.0
	if not route.is_empty():
		var offset := route[0] - position
		var step := minf(offset.length(), 2.55 * delta)
		if step > .0001:
			rotation.y = lerp_angle(rotation.y, atan2(offset.x, offset.z), minf(1, delta * 16))
			position = position.move_toward(route[0], step)
			stride += step / (2 * STEP)
			moving = 1.0
		if position.distance_to(route[0]) < .001:
			route.pop_front()
	elif working > 0:
		rotation.y = lerp_angle(rotation.y, facing, minf(1, delta * 14))
		working = maxf(0, working - delta)
		reach = sin(PI * working / 1.25)
		if working == 0:
			# Leave the animal or crop visible and available for the next tap.
			route.append(Vector3(0, .145, position.z))
	_animate(time, stride, moving, 0, reach)
	_work_pose(reach, 1.0 - working / 1.25)

func _animate(time: float, cycle: float, moving: float, wave: float, reach := 0.0) -> void:
	var swing := sin(TAU*cycle)*moving
	body.position.y = .487-.088*reach+.024*swing*swing+.008*sin(time*3.1)
	body.rotation = Vector3(.59*reach+.083*moving,.114*swing,.054*swing-.062*wave)
	head.rotation = Vector3(-.187+.032*cos(TAU*cycle*2)*moving,-.082*swing+.12*sin(time*1.7),.114*wave)
	hat.rotation.x = -.244+.032*swing+.077*wave
	scarf.rotation.x = .48*moving+.17*sin(time*6.3)
	for k in 2:
		_step(k,cycle,moving)
		var side := -1.0 if k == 0 else 1.0
		var hello := wave if k == 1 else 0.0
		arms[k].rotation = Vector3(-1.18*reach-side*.66*cos(TAU*cycle)*moving,0,side*(.236+1.62*hello))
		elbows[k].rotation = Vector3(-.29-.24*moving,0,hello*(1.09+.48*sin(time*13)))
		eyes[k].scale.y = 1.0-.94*smoothstep(.93,1.0,cos(time*2.35))
