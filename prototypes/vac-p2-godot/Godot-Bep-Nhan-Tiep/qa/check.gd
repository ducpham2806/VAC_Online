extends SceneTree
var n:=0
var ok:=0
func _initialize() -> void:call_deferred("run")
func check(good:bool,label:String)->void:
	n+=1
	if good:ok+=1
	print("PASS " if good else "FAIL ",label)
func run()->void:
	var p=load("res://Preview.tscn").instantiate()
	p.auto_tick=false
	root.size=Vector2i(844,390) if OS.get_environment("VAC_BEP_VIEW")=="compact" else Vector2i(1280,720)
	root.add_child(p)
	for k in range(2):
		p.start(k)
		var label=p.get("bowl_label")
		var due:=int(p.cases[k].duration)
		check(not p.ready() and p.steam_frame()==-1,"idle")
		p.next_button.pressed.emit()
		check(p.ready_at==due and p.steam_frame()>=0,"start actual cook")
		p.next_button.pressed.emit()
		check(p.ready_at==due and p.steam_frame()>=0 and not p.ready(),"early collect and cook both reject")
		p.next_button.pressed.emit()
		check(p.ready_at==due and p.ready() and p.steam_frame()==-1,"time ready but early next cook rejected")
		p.next_button.pressed.emit()
		check(p.ready_at==due*2 and not p.ready() and p.steam_frame()>=0,"mixed accepted collect/cook starts next timer")
		check(label!=null and label.text=="Cơm đã nhận: 1","exactly one dish claimed")
		p.reopen_button.pressed.emit()
		check(p.ready_at==due*2 and not p.ready() and label!=null and label.text=="Cơm đã nhận: 1","reopen retains next timer and first dish")
		p.next_button.pressed.emit()
		check(p.ready_at==due*2 and p.steam_frame()>=0 and label!=null and label.text=="Cơm đã nhận: 1","early claim on second preserves timer and count")
		p.next_button.pressed.emit()
		check(not p.ready() and p.steam_frame()==-1 and label!=null and label.text=="Cơm đã nhận: 2","second mixed receipt returns idle and counts once")
		p.reopen_button.pressed.emit()
		check(not p.ready() and p.steam_frame()==-1 and label!=null and label.text=="Cơm đã nhận: 2","no collect or steam replay at final reopen")
	print("RESULT ",ok,"/",n)
	quit(0 if ok==n else 1)
