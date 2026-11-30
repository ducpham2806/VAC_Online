extends SceneTree
const SCENE=preload("res://Preview.tscn")
var total:=0
var bad:=0
func _initialize()->void:
	call_deferred("run")
func ck(ok:bool,name:String)->void:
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
	var image:Image=p.ATLAS.get_image()
	for i in range(8):ck(image.get_region(Rect2i(i*24,0,24,24)).get_used_rect().has_area(),"nonempty frame %d" % i)
	for lane in range(2):
		var reduce:bool=lane==1
		p.motion_button.toggled.emit(reduce)
		var count:int=p.count
		ck(p.current.key=="opening" and p.frame(lane)==-1,"no effect before pickup")
		p.take_button.pressed.emit()
		ck(p.current.key=="early" and not p.current.ok and p.current.qty==0 and p.frame(lane)==-1,"actual too-early click quiet")
		p.next_button.pressed.emit()
		ck(p.current.key=="first_ready" and p.current.board[lane].mature and p.frame(lane)==-1,"readiness alone no pickup")
		ck(p.current.board[1-lane].mature and p.frame(1-lane)==-1,"ripe neighbor remains quiet")
		p.take_button.pressed.emit()
		ck(p.current.key=="first" and p.current.qty==1 and p.current.after-p.current.before==1,"first collect exactly one egg")
		ck(p.current.board[lane].stocked and p.current.board[lane].cycles>0 and not p.current.board[lane].mature,"first pick keeps hen and waits new cycle")
		ck(p.frame(lane)==(3 if reduce else 0) and p.frame(1-lane)==-1 and p.count==count+1,"one effect on true target only")
		p.advance(0.37)
		ck(p.frame(lane)==(3 if reduce else 4),"animated/static cue")
		p.advance(0.36)
		ck(p.frame(lane)==-1,"finite effect")
		p._apply(p.current)
		ck(p.frame(lane)==-1 and p.count==count+1,"dedupe identical receipt")
		p.load_button.pressed.emit()
		ck(p.frame(lane)==-1 and p.count==count+1 and p.current.after==1,"reload preserves inventory and silence")
		p.next_button.pressed.emit()
		p.take_button.pressed.emit()
		ck(p.current.key=="first_retry" and not p.current.ok and p.frame(lane)==-1,"same-cycle retry quiet")
		p.next_button.pressed.emit()
		ck(p.current.key=="last_ready" and p.current.board[lane].cycles==1 and p.frame(lane)==-1,"last readiness distinct from transfer")
		p.take_button.pressed.emit()
		ck(p.current.key=="last" and p.current.qty==1 and not p.current.board[lane].stocked,"last collect exactly one and clears target")
		ck(p.current.board[1-lane].stocked and p.frame(lane)>=0 and p.frame(1-lane)==-1 and p.count==count+2,"last cue still stays on vacated target")
		p.load_button.pressed.emit()
		p.next_button.pressed.emit()
		ck(p.current.key=="last_reload" and p.frame(lane)==-1 and p.count==count+2,"load final keeps vacancy, no replay")
		p.take_button.pressed.emit()
		ck(not p.current.ok and p.frame(lane)==-1 and p.take_button.disabled,"empty target cannot collect twice")
		p.switch_button.pressed.emit()
		ck(p.current.key=="opening" and p.frame(lane)==-1,"switch test case clean")
	var cold=fresh()
	var last:Dictionary=cold.cases[0].rows[7].duplicate(true)
	cold._apply(last,true)
	ck(cold.frame(0)==-1 and cold.count==0,"cold reload of real receipt quiet")
	var other=fresh()
	var wrong:Dictionary=last.duplicate(true)
	wrong.receiptTarget=wrong.board[1].id
	other._apply(wrong)
	ck(other.frame(0)==-1 and other.count==0,"mismatched tile cannot start pickup")
	print("Godot checks: %d/%d" % [total-bad,total])
	quit(0 if bad==0 else 1)
