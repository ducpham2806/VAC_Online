extends SceneTree
var checks := 0
var passed := 0
func _initialize() -> void: call_deferred("run")
func check(ok:bool, label:String) -> void:
	checks+=1
	if ok: passed+=1
	else: push_error(label)

func run() -> void:
	var p=load("res://Preview.tscn").instantiate()
	root.add_child(p)
	p.running=false
	for n in range(2):
		p.start(n)
		var row:Dictionary=p.cases[n]
		var t:String=row.primary
		var other:String=row.neighbor
		check(p.frame(t)==-1 and p.frame(other)==-1,"initial quiet")
		p.next_button.pressed.emit()
		check(p.cursor==1 and not p.cleared.has(t) and p.frame(t)==-1,"insufficient energy no effects")
		p.next_button.pressed.emit()
		check(p.cursor==2 and p.cleared.has(t) and p.frame(t)==0,"exact accepted clear emits once")
		check(not p.cleared.has(other) and p.frame(other)==-1,"neighbor remains")
		p.tick(0.19)
		check(p.frame(t)==3,"timer advances")
		p.next_button.pressed.emit()
		check(p.cursor==3 and p.frame(t)==3,"retry does not restart")
		check(not p.play_receipt(row.receipts[1]) and p.frame(t)==3,"duplicate accepted receipt does not replay")
		p.tick(0.36)
		check(p.frame(t)==-1,"exact bounded animation")
		p.next_button.pressed.emit()
		check(p.cursor==4 and p.playing.is_empty(),"rock clear does not emit wood")
		p.next_button.pressed.emit()
		check(p.cursor==5 and p.frame(other)==0 and p.cleared.has(other),"second real tree emits independently")
		check(p.frame(t)==-1,"first tree does not replay")
		p.restore_button.pressed.emit()
		check(p.cleared.size()==2 and p.playing.is_empty(),"restore state only")
		check(not p.play_receipt(row.receipts[4]),"restore does not replay old accepted")
		p.start(n)
		p.restore_button.pressed.emit()
		check(p.cleared.size()==2 and p.playing.is_empty(),"fresh scene restore also silent")
		check(not p.play_receipt(row.receipts[4]) and p.playing.is_empty(),"fresh restore denies delayed event")
	var image:Image=p.FX.get_image()
	check(image.get_width()==288 and image.get_height()==24,"atlas 9x32x24")
	for f in range(9):
		check(image.get_region(Rect2i(f*32,0,32,24)).get_used_rect().has_area(),"nonempty frame")
	print("Godot checks: ",passed,"/",checks)
	quit(0 if passed==checks else 1)
