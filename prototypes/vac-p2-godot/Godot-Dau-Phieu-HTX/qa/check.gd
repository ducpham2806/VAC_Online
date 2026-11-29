extends SceneTree
const SCENE=preload("res://Preview.tscn")
var checks:=0
var errors:=0
func _initialize() -> void:
	call_deferred("run")
func ck(b:bool,s:String) -> void:
	checks+=1
	if not b:
		errors+=1
		print("FAIL ",s)
func fresh():
	var scene=SCENE.instantiate()
	root.add_child(scene)
	scene.set_process(false)
	return scene
func run() -> void:
	var p=fresh()
	ck(p.ATLAS.get_size()==Vector2(192,24),"atlas dimensions")
	ck(p.texture_filter==CanvasItem.TEXTURE_FILTER_NEAREST,"nearest")
	var img:Image=p.ATLAS.get_image()
	for i in range(8):
		ck(img.get_region(Rect2i(i*24,0,24,24)).get_used_rect().has_area(),"alpha frame %d" % i)
	for route in range(2):
		var s:int=p.starts
		var slot:=0 if route==0 else 2
		var old:=1 if route==0 else 3
		ck(p.current.label=="open" and p.frame()==-1,"open quiet")
		p.next_button.pressed.emit()
		ck(p.current.label=="denied" and p.current.ok==false and p.frame()==-1 and p.starts==s,"missing goods quiet")
		p.next_button.pressed.emit()
		ck(p.current.label=="ready" and p.current.ok==true and p.frame()==-1,"harvest doesn't stamp")
		p.motion_button.toggled.emit(route==1)
		p.next_button.pressed.emit()
		ck(p.current.label=="accepted" and p.active_slot==slot and p.starts==s+1,"right slot only")
		ck(p.stamped_id==old and int(p.current.board[slot].id)==4 and p.stamped_id!=4,"stamp consumed ID, not replacement")
		ck(p.frame()==(0 if route==0 else 3),"initial motion preference")
		p.advance(0.23)
		ck(p.frame()==3,"moving sample reaches frame 3 and reduced stays there")
		p.advance(0.226)
		ck(p.frame()==(6 if route==0 else 3),"motion vs static")
		p.advance(0.15)
		ck(p.frame()==-1 and p.stamped_id==-1,"same finite lifetime")
		var saved:Dictionary=p.current.duplicate(true)
		p._apply(saved)
		ck(p.frame()==-1 and p.starts==s+1,"replayed exact receipt cannot stamp")
		p.load_button.pressed.emit()
		ck(p.frame()==-1 and p.current.board[slot].id==4,"load with replacement present quiet")
		p.next_button.pressed.emit()
		ck(p.current.label=="restore" and p.frame()==-1 and p.next_button.disabled,"fixture reopen quiet")
		p.switch_button.pressed.emit()
		ck(p.frame()==-1,"other case starts quiet")
	var clean=fresh()
	var positive:Dictionary=clean.cases[0].states[3].duplicate(true)
	clean._apply(positive,true)
	ck(clean.frame()==-1 and clean.starts==0,"cold reopen guard")
	var declined=fresh()
	var failed:Dictionary=positive.duplicate(true)
	failed.ok=false
	declined._apply(failed)
	ck(declined.frame()==-1 and declined.starts==0,"explicit success guard")
	var wrong=fresh()
	var bad:Dictionary=positive.duplicate(true)
	bad.slot=2
	wrong._apply(bad)
	ck(wrong.frame()==-1 and wrong.starts==0,"wrong slot replacement guard")
	print("Godot checks: %d/%d" % [checks-errors,checks])
	quit(0 if errors==0 else 1)
