extends RefCounted
## Decorative meshes use the same instancing pass as the rest of the farm.
const WOOD := Color("#9f5328")
const HONEY := Color("#e4a654")
const IRON := Color("#42455a")
const BRASS := Color("#f9b93c")
const LINEN := Color("#ffeac2")
const INK := Color("#552e22")
const FINISHES := {"glaze":0, "board":1, "masonry":2, "plaster":3, "pane":4, "straw":5, "foliage":6}

static func paint(tint: Color, finish: int) -> ShaderMaterial:
	var mat := ShaderMaterial.new()
	mat.shader = preload("Painted.gdshader")
	mat.set_shader_parameter("dye",tint)
	mat.set_shader_parameter("finish",finish)
	return mat

var yard
var base: Vector3
var scale_factor: float
func _piece(shape: String, p: Vector3, size: Vector3, color: Color, tilt := Vector3.ZERO) -> void:
	yard._piece(shape,base+p*scale_factor,size*scale_factor,color,tilt)

func _disc(p: Vector3, radius: float, depth: float, color: Color) -> void:
	_piece("prism",p,Vector3(radius*2,depth,radius*2),color,Vector3(PI/2,0,0))

func _barrel(p: Vector3, s: float) -> void:
	_piece("prism",p+Vector3.UP*.31*s,Vector3(.52,.62,.52)*s,WOOD)
	for k in 9:
		var a := TAU*k/9.0
		_piece("board",p+Vector3(.25*cos(a),.31,.25*sin(a))*s,Vector3(.07,.65,.173)*s,HONEY.darkened(.13*(k%3)),Vector3(0,-a,0))
	for h in [.13,.51]:
		_piece("prism",p+Vector3.UP*h*s,Vector3(.61,.065,.61)*s,IRON)

func build(farm: Node3D) -> void:
	yard = farm
	base = yard.STORE
	scale_factor = 1.0
	_front(false)
	_barrel(Vector3(1.65,0,1.0),.91)
	_barrel(Vector3(1.92,0,.69),.63)
	base = yard.COOP_ORIGIN
	scale_factor = .77
	_front(true)
	base = yard.HTX_ORIGIN
	scale_factor = 1.0
	_market()
	base = yard.KITCHEN_ORIGIN
	_kitchen()
	base = Vector3(0,.14,-3.31)
	_well()

func _front(coop: bool) -> void:
	var trim := Color("#216181") if coop else Color("#a54422")
	# Rounded brow with a carved centre badge.
	_piece("board",Vector3(0,1.39,1.13),Vector3(3.21,.19,.22),trim)
	for x in [-1.44,-1.19,-.84,.84,1.19,1.44]:
		_piece("board",Vector3(x,1.38,1.18),Vector3(.13,.13,.46),HONEY,Vector3(.28,0,0))
	for k in 9:
		var a := (k-4)*.36
		var pos := Vector3(.55*sin(a),1.20+.47*cos(a),1.34)
		_piece("board",pos,Vector3(.217,.19,.45),trim,Vector3(0,0,-a))
		_piece("glaze",pos+Vector3(sin(a)*.097,cos(a)*.097,0),Vector3(.246,.127,.46),Color("#299ab4") if coop else Color("#ed7426"),Vector3(0,0,-a))
	_disc(Vector3(0,1.43,1.48),.306,.15,INK)
	_disc(Vector3(0,1.43,1.57),.26,.065,BRASS)
	_disc(Vector3(0,1.43,1.61),.217,.042,trim)
	if coop:
		_piece("facets",Vector3(0,1.42,1.64),Vector3(.256,.34,.13),LINEN)
	else:
		for k in 3:
			for sign_x in [-1,1]:
				_piece("facets",Vector3(.061*sign_x,1.34+k*.091,1.65),Vector3(.073,.149,.068),LINEN,Vector3(0,0,-sign_x*.65))
	for side in [-1,1]:
		_piece("board",Vector3(side*.426,.58,1.18),Vector3(.13,1.15,.16),WOOD)
		for h in [.22,.87]:
			_piece("tile",Vector3(side*.426,h,1.18),Vector3(.161,.103,.189),IRON)
			_disc(Vector3(side*.426,h,1.282),.032,.026,BRASS)
		_piece("board",Vector3(.84*side,.82,1.117),Vector3(.49,.055,.055),HONEY)
		for h in [.41,1.18]:
			_piece("board",Vector3(1.397,h,0),Vector3(.113,.108,2.04),WOOD)
	# Loft vents, timber braces and a small side window.
	if not coop:
		_piece("board",Vector3(1.412,.79,.02),Vector3(.08,.63,.73),INK)
		_piece("pane",Vector3(1.466,.79,.02),Vector3(.046,.48,.58),Color("#93dcd6"))
		for z in [-.12,.12]:
			_piece("board",Vector3(1.5,.8,z),Vector3(.065,.51,.053),HONEY)
		for k in 3:
			_piece("board",Vector3(1.384,1.43+.114*k,0),Vector3(.085,.068,.59-k*.095),INK)
		for h in [.19,.86]:
			for sign_x in [-1,1]:
				_disc(Vector3(.26*sign_x,h+.07,1.167),.027,.026,BRASS)
	else:
		for k in 5:
			_piece("board",Vector3((k-2)*.133,.52,1.108),Vector3(.127,.82,.064),HONEY)
		_piece("board",Vector3(0,.52,1.149),Vector3(.83,.095,.061),WOOD,Vector3(0,0,.79))
		for x in [-.26,.26]:
			_piece("straw",Vector3(x,1.93,0),Vector3(.13,.4,.15),HONEY)
	for k in 7:
		_piece("prism",Vector3((k-3)*.49,2.082,0),Vector3(.287,.415,.287),trim.lightened(.22),Vector3(0,0,PI/2))

func _well() -> void:
	for row in 2:
		for k in 10:
			var a := TAU*(k+row*.5)/10.0
			_piece("masonry",Vector3(.536*cos(a),.125+.22*row,.536*sin(a)),Vector3(.163,.219,.336),Color("#b7a491"),Vector3(0,-a,0))
	_piece("prism",Vector3(0,1.10,0),Vector3(.134,1.56,.134),WOOD,Vector3(0,0,PI/2))
	for k in 7:
		_piece("prism",Vector3((k-3)*.052,1.10,0),Vector3(.21,.049,.21),HONEY,Vector3(0,0,PI/2))
	_piece("prism",Vector3(0,.889,.105),Vector3(.033,.48,.033),HONEY)
	_piece("board",Vector3(.78,.974,0),Vector3(.074,.32,.078),IRON)
	_piece("prism",Vector3(.89,.825,0),Vector3(.079,.29,.079),HONEY,Vector3(0,0,PI/2))
	_barrel(Vector3(.57,0,.57),.62)

func _market() -> void:
	_barrel(Vector3(-.94,0,.19),.81)
	for k in 7:
		var x := (k-3)*.222
		var stripe := LINEN if k%2 else Color("#d73d2c")
		_piece("tile",Vector3(x,1.289,.73),Vector3(.225,.071,.47),stripe,Vector3(.34,0,0))
		_piece("facets",Vector3(x,1.162,.933),Vector3(.222,.208,.08),stripe)
	for j in 3:
		var bin := Vector3((j-1)*.436,.35,.536)
		for k in 3:
			_piece("board",bin+Vector3(0,k*.108,0),Vector3(.419,.099,.098),HONEY)
		for x in [-.158,.158]:
			_piece("board",bin+Vector3(x,.10,.06),Vector3(.056,.356,.064),WOOD)
		for k in 4:
			_piece("facets",bin+Vector3(.081*(k-1.5),.452+sin(k)*.094,-.08),Vector3.ONE*.143,[Color("#dc3922"),BRASS,Color("#74b526")][j])

func _kitchen() -> void:
	_piece("masonry",Vector3(-.51,1.91,-.46),Vector3(.419,.127,.384),Color("#92857f"))
	_piece("box",Vector3(-.51,1.981,-.46),Vector3(.262,.04,.215),IRON)
	for side in [-1,1]:
		_piece("board",Vector3(.527*side,1.044,-.119),Vector3(.103,.49,.11),WOOD,Vector3(0,0,-side*.755))
	for k in 5:
		var at := Vector3(-.945,.105+floori(k/3.0)*.169,.073+(k%3)*.19)
		_piece("prism",at,Vector3(.187,.55,.187),WOOD,Vector3(0,0,PI/2))
		_piece("prism",at+Vector3.RIGHT*.28,Vector3(.144,.022,.144),HONEY,Vector3(0,0,PI/2))
