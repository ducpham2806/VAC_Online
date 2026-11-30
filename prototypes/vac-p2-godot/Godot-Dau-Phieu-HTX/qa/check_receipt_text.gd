extends SceneTree
const SCENE=preload("res://Preview.tscn")
var checks := 0
var errors := 0
func _initialize() -> void:
	call_deferred("run")
func ck(ok:bool, label:String) -> void:
	checks+=1
	if not ok:
		errors+=1
		print("FAIL ",label)
func get_text(scene:Node) -> String:
	var line := scene.get_node_or_null("DeliveryReceipt") as Label
	return "" if line == null else line.text
func fresh():
	var p=SCENE.instantiate()
	root.add_child(p)
	p.set_process(false)
	return p
func advance_to_ready(p:Node) -> void:
	p.next_button.pressed.emit()
	p.next_button.pressed.emit()
func run() -> void:
	var compact := "--compact" in OS.get_cmdline_user_args()
	root.size=Vector2i(844,390) if compact else Vector2i(1280,720)
	for route in range(2):
		for prefers_reduced in [false,true]:
			var p=fresh()
			if route==1:
				p.switch_button.pressed.emit()
			p.motion_button.button_pressed=prefers_reduced
			var baseline_starts: int=p.starts
			ck(get_text(p)=="" and p.frame()==-1,"no receipt on open")
			p.next_button.pressed.emit()
			ck(get_text(p)=="" and p.frame()==-1 and p.starts==baseline_starts,"denial quiet")
			p.next_button.pressed.emit()
			ck(get_text(p)=="" and p.frame()==-1 and p.starts==baseline_starts,"harvest alone quiet")
			p.next_button.pressed.emit()
			var old_id := 1 if route==0 else 3
			var slot := 0 if route==0 else 2
			var expected := "Đã giao phiếu #%d · Ô %d nhận phiếu mới #4" % [old_id,slot+1]
			var line := p.get_node_or_null("DeliveryReceipt") as Label
			ck(get_text(p)==expected,"consumed ID distinct from actual replacement UI text")
			ck(p.stamped_id==old_id and p.active_slot==slot and p.starts==baseline_starts+1,"existing effect owns only confirmed slot")
			ck(p.current.board[slot].id==4 and int(p.current.stock)==1 and int(p.current.gold)==(14 if route==0 else 22),"same inventory, award and replacement fixtures")
			await process_frame
			ck(line!=null and line.position.y>=p.caption.position.y+p.caption.size.y-2 and line.position.y+line.get_minimum_size().y<=p.next_button.position.y and line.position.x+line.get_minimum_size().x<=760.0,"real Label local bounds above controls and inside design width")
			p.advance(.30)
			ck(p.frame()==(3 if prefers_reduced else 4) and get_text(p)==expected,"original static/moving effect path")
			p.advance(.301)
			ck(p.frame()==-1 and p.stamped_id==-1 and p.active_slot==-1 and get_text(p)==expected,"receipt outlives stamp in either mode")
			p.motion_button.button_pressed=not prefers_reduced
			ck(get_text(p)==expected and p.frame()==-1,"post-effect preference cannot clear text or replay stamp")
			p._apply(p.current.duplicate(true))
			ck(get_text(p)==expected and p.starts==baseline_starts+1 and p.frame()==-1,"equivalent receipt preserves reading without replay")
			p.load_button.pressed.emit()
			ck(get_text(p)=="" and p.current.board[slot].id==4 and p.starts==baseline_starts+1 and p.frame()==-1,"explicit restore clears receipt without undoing replacement")
			p.next_button.pressed.emit()
			ck(get_text(p)=="" and p.next_button.disabled and p.frame()==-1,"planned restore state quiet")
			p.queue_free()
			await process_frame
	for restored in [false,true]:
		var p=fresh()
		advance_to_ready(p)
		var forged:Dictionary=p.cases[0].states[3].duplicate(true)
		if not restored:
			forged.ok=false
		p._apply(forged,restored)
		ck(get_text(p)=="" and p.starts==0 and p.frame()==-1,"denied/cold restore never fabricates receipt")
		p.queue_free()
	var p=fresh()
	advance_to_ready(p)
	p.next_button.pressed.emit()
	p.switch_button.pressed.emit()
	ck(get_text(p)=="" and p.frame()==-1 and p.route==1,"switch fixture clears previous receipt")
	p.queue_free()
	await process_frame
	print("HTX_RECEIPT_TEXT %s: %d/%d" % ["compact" if compact else "wide",checks-errors,checks])
	quit(0 if errors==0 else 1)
