extends SceneTree
const SCENE=preload("res://Preview.tscn")
var checks:=0
var bad:=0
func _initialize()->void:
	call_deferred("run")
func ck(ok:bool,name:String)->void:
	checks+=1
	print(("PASS " if ok else "FAIL ")+name)
	if not ok:bad+=1
func fresh():
	var s=SCENE.instantiate()
	root.add_child(s)
	s.set_process(false)
	return s
func run()->void:
	var size:=Vector2i(844,390) if OS.get_environment("VAC_HEN_VIEW")=="compact" else Vector2i(1280,720)
	root.size=size
	var p=fresh()
	ck(p.ATLAS.get_size()==Vector2(192,24) and p.texture_filter==CanvasItem.TEXTURE_FILTER_NEAREST,"reused raster atlas")
	for first in range(2):
		var other:=1-first
		var reduce:=first==1
		p.motion_button.set_pressed_no_signal(reduce)
		p.motion_button.toggled.emit(reduce)
		var before:int=p.count
		ck(p.current.board[first].mature and not p.current.board[other].mature and p.active.is_empty(),"staggered authentic opening, no cue")
		p.take_button.pressed.emit()
		ck(p.current.key=="mixed" and p.current.results==[true,false,false] and p.current.after==1,"actual mixed batch keeps one egg")
		ck(p.frame(first)==(3 if reduce else 0) and p.frame(other)==-1 and p.count==before+1,"early and duplicate tail do not suppress accepted first cue")
		ck(p.current.board[first].due>p.current.board[other].due and p.current.board[other].cycles==p.current.board[first].cycles+1,"untouched sibling timer")
		p._apply(p.current.duplicate(true))
		ck(p.active.is_empty() and p.count==before+1,"duplicate response does not replay")
		p.load_button.pressed.emit()
		ck(p.active.is_empty() and p.current.after==1 and p.status.text.begins_with("Nạp lại"),"snapshot persists first egg without cue")
		p.take_button.pressed.emit()
		ck(p.current.key=="mixed_reload" and p.active.is_empty(),"historical reopen row quiet")
		p.take_button.pressed.emit()
		ck(p.current.key=="dual" and p.current.results==[true,true,false] and p.current.after==3,"dual acceptance with trailing duplicate")
		ck(p.frame(first)==(3 if reduce else 0) and p.frame(other)==(3 if reduce else 0) and p.count==before+3,"one independent cue per accepted slot")
		ck(p.status.text.begins_with("Đã thu 2 ô"),"visible status distinguishes dual success")
		p.advance(.37)
		ck(p.frame(first)==(3 if reduce else 4) and p.frame(other)==(3 if reduce else 4),"both animation frames or reduced-static")
		p.advance(.36)
		ck(p.active.is_empty() and p.frame(first)==-1 and p.frame(other)==-1,"both finite effects expire")
		p.take_button.pressed.emit()
		ck(p.current.key=="dual_reload" and p.current.after==3 and p.active.is_empty(),"reload keeps totals and no repeat effects")
		p.take_button.pressed.emit()
		ck(p.current.key=="retry" and p.current.results==[false,false] and p.current.after==3 and p.active.is_empty(),"unready retries silent")
		ck(p.take_button.disabled,"finite offline route")
		p.switch_button.pressed.emit()
		ck(p.current.key=="opening" and p.active.is_empty(),"switch clean, no cue")
	var q=fresh()
	var dual:Dictionary=q.cases[0].rows[3].duplicate(true)
	q._apply(dual,true)
	ck(q.count==0 and q.active.is_empty(),"cold snapshot with accepted metadata never animates")
	for defect in ["unknown","repeat","delta","length"]:
		var invalid:Dictionary=dual.duplicate(true)
		match defect:
			"unknown":invalid.targetIds[0]="unknown"
			"repeat":invalid.targetIds[0]=invalid.targetIds[1]
			"delta":invalid.after+=1
			"length":invalid.results.pop_back()
		q._apply(invalid)
		ck(q.count==0 and q.active.is_empty(),"invalid receipt quiet "+defect)
	print("RESULT %d/%d" % [checks-bad,checks])
	quit(0 if bad==0 else 1)
