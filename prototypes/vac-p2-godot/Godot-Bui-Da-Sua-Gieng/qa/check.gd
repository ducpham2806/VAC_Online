extends SceneTree
var checks:=0
var failed:=0
func _initialize()->void:call_deferred("run")
func check(a:bool,s:String)->void:
	checks+=1
	if not a:
		failed+=1
		printerr("FAIL: ",s)
func run()->void:
	var p=load("res://Preview.tscn").instantiate()
	root.add_child(p)
	p.auto_tick=false
	for i in range(2):
		p.open_case(i)
		check(not p.repaired and p.frame()==-1,"broken well initial")
		for j in range(4):
			var r:Dictionary=p.data.receipts[j]
			check(p.accept(r)==(j==2),"accepted exact true repair only")
			check(p.repaired==(j>=2),"stock art state")
			check(p.frame()==(0 if j==2 else -1),"effect transition correct")
			if j==2:
				p.tick(p.STEP*1.5)
				check(p.frame()==1,"deterministic frame")
				check(not p.accept(r) and p.frame()==1,"duplicate does not restart")
				p.tick(p.STEP*p.COUNT)
				check(p.frame()==-1,"ends after 0.5 s")
		p.open_case(i)
		check(p.accept(p.data.receipts[2]),"reset can replay genuine receipt")
		p.restore(p.data.restored)
		check(p.frame()==-1 and p.repaired,"restore only corrected art")
		check(not p.accept(p.data.receipts[2]),"restore cannot restart past receipt")
		p.open_case(i)
		p.restore(p.data.restored)
		var copy:Dictionary=p.data.receipts[2].duplicate()
		copy.structure="HOUSE"
		check(not p.accept(copy) and p.frame()==-1,"unrelated successful repair silent")
	var out=OS.get_environment("VAC_DUST_POSITIONS")
	if out!="":
		var f:=FileAccess.open(out,FileAccess.WRITE)
		f.store_string(JSON.stringify({"center":[p.CENTER.x,p.CENTER.y],"count":p.COUNT,"step":p.STEP})+"\n")
	print("Godot checks: ",checks-failed,"/",checks)
	quit(0 if failed==0 else 1)
