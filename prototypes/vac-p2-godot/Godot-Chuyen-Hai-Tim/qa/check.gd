extends SceneTree
const SCENE=preload("res://Preview.tscn")
var checks:=0
var failed:=0
func _initialize()->void:
	call_deferred("run")
func ck(test:bool, label:String)->void:
	checks+=1
	if not test:
		failed+=1
		print("FAIL ",label)
func fresh():
	var s=SCENE.instantiate()
	root.add_child(s)
	s.set_process(false)
	return s
func run()->void:
	var p=fresh()
	ck(p.ATLAS.get_size()==Vector2(192,24),"atlas dimensions")
	ck(p.texture_filter==CanvasItem.TEXTURE_FILTER_NEAREST,"nearest raster")
	var im:Image=p.ATLAS.get_image()
	for i in range(8):
		ck(im.get_region(Rect2i(i*24,0,24,24)).get_used_rect().has_area(),"nonempty frame %d" % i)
	for route in range(4):
		var gift:bool=route%2==0
		var reduce:bool=route>=2
		var first:int=p.opens
		p.motion_button.toggled.emit(reduce)
		ck(p.current.points==130 and not p.shown and p.story_label.text=="","real 130 base")
		p.next_button.pressed.emit()
		ck(p.current.points==(210 if gift else 150) and not p.shown,"first action does not play story")
		if gift:
			ck(p.status_label.text.contains("lời trò chuyện đầu ngày"),"pending fresh talk")
		else:
			ck(p.status_label.text.contains("Chưa đủ 2 tim"),"first talk still under threshold")
		p.next_button.pressed.emit()
		ck(p.current.points==230 and p.shown==gift,"second action qualifies only in gift-first path")
		if gift:
			verify_open(p,reduce,first)
		else:
			ck(p.status_label.text.contains("chờ lời chào đầu ngày sau"),"gift after used TALK cannot open")
		p.return_button.pressed.emit()
		ck(not p.shown and p.story_label.text=="" and p.frame()==-1,"reload via button never opens")
		p.next_button.pressed.emit()
		ck(p.current.label=="reload" and p.current.seen==gift and not p.shown,"persisted due vs seen")
		p.next_button.pressed.emit()
		ck(p.current.action=="TALK" and not p.shown and p.current.points==230,"same-day TALK no duplicate")
		p.next_button.pressed.emit()
		ck(p.current.label=="next_before" and not p.shown,"next day alone doesn't open")
		p.next_button.pressed.emit()
		ck(p.current.label=="next_talk" and p.shown!=gift and p.current.points==250,"fresh next TALK opens only pending route")
		if not gift:
			verify_open(p,reduce,first)
		else:
			ck(p.story_label.text=="","seen gift-first route no repeat")
		p.next_button.pressed.emit()
		ck(not p.shown and p.opens==first+1 and p.current.seen==true and p.next_button.disabled,"one per NPC and route after final reopen")
		p.switch_button.pressed.emit()
		ck(not p.shown,"switch variant does not replay story")
	var cold=fresh()
	var accepted:Dictionary=cold.routes[0].state[2].duplicate(true)
	cold._apply(accepted,true)
	ck(not cold.shown and cold.opens==0,"cold restore never replays cached accepted TALK")
	var forged=fresh()
	var gift_receipt:Dictionary=accepted.duplicate(true)
	gift_receipt.action="GIFT"
	forged._apply(gift_receipt)
	ck(not forged.shown and forged.opens==0,"non-TALK rejected, despite positive-looking crossing")
	var repeat=fresh()
	var old:Dictionary=accepted.duplicate(true)
	old.opened=false
	repeat._apply(old)
	ck(not repeat.shown and repeat.opens==0,"already-seen flag alone never displays story")
	print("Godot checks: %d/%d" % [checks-failed,checks])
	quit(0 if failed==0 else 1)
func verify_open(p,reduce:bool,previous:int)->void:
	ck(p.story_label.text==p.current.story and p.story_label.text.length()>80 and p.opens==previous+1,"actual NPC story text once")
	ck(p.frame()==(3 if reduce else 0),"initial motion preference")
	p.advance(0.37)
	ck(p.frame()==(3 if reduce else 4),"motion progresses only when enabled")
	p.advance(0.37)
	ck(p.frame()==-1 and p.story_label.text==p.current.story,"cue lifetime does not dismiss story")
