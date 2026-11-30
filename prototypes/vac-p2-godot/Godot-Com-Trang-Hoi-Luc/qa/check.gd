extends SceneTree
const SCENE=preload("res://Preview.tscn")
var total:=0
var bad:=0
func _initialize()->void:
	call_deferred("run")
func ck(ok:bool, name:String)->void:
	total+=1
	if not ok:
		bad+=1
		print("FAIL ",name)
func fresh():
	var s=SCENE.instantiate()
	root.add_child(s)
	s.set_process(false)
	return s
func run()->void:
	var p=fresh()
	ck(p.ATLAS.get_size()==Vector2(192,24),"atlas dimensions")
	ck(p.texture_filter==CanvasItem.TEXTURE_FILTER_NEAREST,"nearest raster")
	var img:Image=p.ATLAS.get_image()
	for i in range(8):ck(img.get_region(Rect2i(i*24,0,24,24)).get_used_rect().has_area(),"nonempty frame %d" % i)
	var expected:=[1,0,5]
	for route in range(3):
		var accept:bool=route!=1
		var reduced:bool=route==2
		var prior:int=p.opens
		p.motion_button.toggled.emit(reduced)
		ck(p.current.key=="ready" and p.current.meal==1 and p.frame()==-1,"plate ready, no effect")
		p.next_button.pressed.emit()
		ck(p.current.key=="ready" and not p.eat_button.disabled,"only use-meal button can request receipt")
		p.eat_button.pressed.emit()
		ck(p.shown==accept and p.opens==prior+(1 if accept else 0),"cue only for accepted meal")
		ck(p.current.hp==(47 if route==2 else 50) and p.current.meal==(0 if accept else 1),"actual final stamina and stock")
		ck(p.amount()==expected[route],"visible amount equals true accepted EAT delta")
		if accept:
			ck(p.frame()==(3 if reduced else 0),"first motion frame")
			p.advance(0.37)
			ck(p.frame()==(3 if reduced else 4),"moves or stays according to preference")
			p.advance(0.36)
			ck(p.frame()==-1 and p.amount()==0,"animation finite")
			p._apply(p.current.duplicate(true))
			ck(p.frame()==-1,"immediate repeat receipt never plays")
		else:
			ck(p.current.before==49 and p.current.hp==50 and p.status.text.contains("Cơm vẫn trong kho"),"natural regen crosses cap and keeps meal")
		p.load_button.pressed.emit()
		ck(p.frame()==-1 and p.amount()==0 and p.current.meal==(0 if accept else 1),"load preserves inventory and silence")
		p.next_button.pressed.emit()
		ck(p.current.key=="restore" and not p.shown,"restore replay silent")
		p.eat_button.pressed.emit()
		ck(p.current.key=="retry" and p.current.ok==false and p.frame()==-1 and p.opens==prior+(1 if accept else 0),"new failed attempt no extra cue")
		p.next_button.pressed.emit()
		ck(p.next_button.disabled and p.frame()==-1,"final board no cue and no loop")
		p.switch_button.pressed.emit()
		ck(p.index==0 and p.frame()==-1,"changing scenario quiet")
	var cold=fresh()
	var saved:Dictionary=cold.cases[0].rows[1].duplicate(true)
	cold._apply(saved,true)
	ck(cold.frame()==-1 and cold.opens==0,"cold restore cached positive EAT silent")
	print("Godot checks: %d/%d" % [total-bad,total])
	quit(0 if bad==0 else 1)
