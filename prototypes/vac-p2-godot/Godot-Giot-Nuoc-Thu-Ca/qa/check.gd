extends SceneTree
var checks:=0
var failed:=0

func _initialize() -> void:
	call_deferred("run")
func check(b:bool, text:String) -> void:
	checks+=1
	if not b:
		failed+=1
		printerr("FAIL: ",text)
func run() -> void:
	var p=load("res://Preview.tscn").instantiate()
	root.add_child(p)
	p.automatic=false
	for i in range(2):
		p.load_case(i)
		check(p.active==[-1.0,-1.0],"empty animation on open")
		check(p.occupied==[true,true],"both real fish initially present")
		for r in p.fixture.receipts:
			var slot:int=p.fixture.ids.find(r.tileId)
			var other:int=1-slot
			var before:int=p.frame(other)
			var fish_before:Array=p.occupied.duplicate()
			var last:int=p.frame(slot)
			check(p.accept(r)==r.ok,"only successful harvest starts splash ["+str(r.serial)+"]")
			check(p.frame(other)==before,"neighbor unaffected")
			if r.ok:
				check(p.frame(slot)==0,"starts at exact first frame")
				check(p.occupied[slot]==r.occupied,"stock fish correct after ordinary/final harvest")
				p.tick(p.STEP*1.5)
				check(p.frame(slot)==1,"advances on fixed ticks")
				check(not p.accept(r) and p.frame(slot)==1,"duplicate receipt does not restart")
				p.tick(p.STEP*p.FRAMES)
				check(p.frame(slot)==-1,"one shot expires")
			else:
				check(p.frame(slot)==last and p.occupied==fish_before,"failed action is silent")
		check(p.occupied==p.fixture.loaded,"final real snapshot")
		p.load_case(i)
		var q:Dictionary=p.fixture.receipts[1]
		check(p.accept(q),"allows genuine next open action")
		p.restore_state(p.fixture.loaded)
		check(p.active==[-1.0,-1.0] and p.occupied==p.fixture.loaded,"restore kills outstanding visual without replay")
		check(not p.accept(q),"restore no replay on already seen receipt")
		check(not p.accept({"tileId":"absent","serial":100,"kind":"FISH_HARVEST","ok":true,"qty":3}),"unknown tile is silent")
	var payload={"centers":p.CENTERS.map(func(v):return [v.x,v.y]),"frames":p.FRAMES,"step":p.STEP}
	var out=OS.get_environment("VAC_SPLASH_POSITIONS")
	if out!="":
		var f:=FileAccess.open(out,FileAccess.WRITE)
		f.store_string(JSON.stringify(payload)+"\n")
	print("Godot checks: ",checks-failed,"/",checks)
	quit(0 if failed==0 else 1)
