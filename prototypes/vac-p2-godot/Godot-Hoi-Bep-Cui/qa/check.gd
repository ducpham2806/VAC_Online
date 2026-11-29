extends SceneTree
var checks:=0
var ok:=0
func _initialize() -> void:call_deferred("run")
func check(out:bool,label:String) -> void:
	checks+=1
	if out:ok+=1
	else:push_error(label)
func run() -> void:
	var p=load("res://Preview.tscn").instantiate()
	root.add_child(p)
	p.auto_tick=false
	for route in range(2):
		p.start(route)
		var want:String=p.cases[route].id
		var due:=int(p.cases[route].duration)
		check(p.steam_frame()==-1 and not p.ready(),"idle is quiet")
		p.next_button.pressed.emit()
		check(p.steam_frame()==-1 and not p.ready(),"denied COOK is quiet")
		p.next_button.pressed.emit()
		check(p.steam_frame()==0 and p.recipe==want and p.ready_at==due,"accepted actual COOK starts steam")
		p.next_button.pressed.emit()
		check(p.steam_frame()==0 and p.recipe==want and p.ready_at==due,"busy retry cannot cancel or re-time")
		p.reopen_button.pressed.emit()
		check(p.steam_frame()==0 and p.clock_ms==77,"reopen continuing cook uses saved clock")
		p.next_button.pressed.emit()
		check(p.steam_frame()>=0 and not p.ready(),"one millisecond before done still steaming")
		p.reopen_button.pressed.emit()
		check(p.steam_frame()>=0 and p.clock_ms==due-1,"reopen before boundary stays active")
		p.next_button.pressed.emit()
		check(p.steam_frame()==-1 and p.ready(),"exact due time stops")
		p.reopen_button.pressed.emit()
		check(p.steam_frame()==-1 and p.ready(),"reopen ready state never replays steam")
		p.next_button.pressed.emit()
		check(p.recipe=="" and not p.ready() and p.steam_frame()==-1,"collect returns idle")
		p.next_button.pressed.emit()
		check(not p.ready() and p.steam_frame()==-1,"duplicate collect stays idle")
		p.start(route)
		var forged:Dictionary=p.cases[route].states[2].duplicate()
		forged.accepted=false
		p.apply_receipt(forged)
		check(p.ready_at<0 and p.steam_frame()==-1,"rejected receipt with stale payload must stay idle")
		p.load_snapshot(p.cases[route].states[4])
		p.auto_tick=true
		p._process(0.001)
		p.auto_tick=false
		check(p.clock_ms==due and p.ready() and p.steam_frame()==-1,"normal _process crosses exact deadline")
	var img:Image=p.STEAM.get_image()
	check(img.get_size()==Vector2i(192,28),"8 x 24x28 atlas")
	for frame in range(8):
		check(img.get_region(Rect2i(frame*24,0,24,28)).get_used_rect().has_area(),"frame contains visible alpha")
	print("Godot checks: ",ok,"/",checks)
	quit(0 if ok==checks else 1)
