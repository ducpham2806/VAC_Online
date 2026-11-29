extends SceneTree
const PREVIEW = preload("res://Preview.tscn")
var failures := 0
var checks := 0

func _initialize() -> void:
	call_deferred("_run")

func check(ok:bool, what:String) -> void:
	checks+=1
	if not ok:
		failures+=1
		print("FAIL ",what)

func _run() -> void:
	var p = PREVIEW.instantiate()
	root.add_child(p)
	p.set_process(false)
	check(p.texture_filter==CanvasItem.TEXTURE_FILTER_NEAREST,"native nearest")
	check(p.ATLAS.get_size()==Vector2(160,26),"exact atlas size")
	var image:Image=p.ATLAS.get_image()
	for f in range(8):
		var bounds := image.get_region(Rect2i(f*20,0,20,26)).get_used_rect()
		check(bounds.size.x>0 and bounds.size.y>0,"alpha frame %d" % f)
	for ix in range(2):
		var initial:int=p.cue_starts
		check(p.case_index==ix and p.current.key=="empty" and p.current.ok==false and p.cue_frame()==-1, "missing gift quiet")
		p.step_button.pressed.emit()
		check(p.current.key=="ready" and p.current.ok==true and p.cue_frame()==-1,"harvest doesn't start heart")
		p.step_button.pressed.emit()
		check(p.current.key=="first" and p.current.ok==true and p.cue_starts==initial+1 and p.cue_frame()==0, "first accepted liked cue")
		for frame in range(1,8):
			p.advance(0.091)
			check(p.cue_frame()==frame, "sequential frame %d" % frame)
		p.advance(0.09)
		check(p.cue_frame()==-1 and p.cue_starts==initial+1,"ends after 8 frames")
		p._apply(p.current)
		check(p.cue_frame()==-1 and p.cue_starts==initial+1,"duplicate identical receipt does not replay")
		p.restore_button.pressed.emit()
		check(p.current.points==80 and p.cue_frame()==-1 and p.cue_starts==initial+1,"restore successful receipt preserves points and silence")
		p.step_button.pressed.emit()
		check(p.current.key=="repeat" and p.current.ok==false and p.current.liked==true and p.cue_frame()==-1,"known liked and same-day refusal quiet")
		p.step_button.pressed.emit()
		check(p.current.key=="restore" and p.cue_frame()==-1,"persisted like doesn't raise heart")
		p.reduce_button.set_pressed_no_signal(true)
		p.reduce_button.toggled.emit(true)
		p.step_button.pressed.emit()
		check(p.current.key=="next" and p.current.day>0 and p.current.gain==80 and p.cue_frame()==2 and p.cue_starts==initial+2,"second day fresh receipt, static option")
		p.advance(0.40)
		check(p.cue_frame()==2,"static pose stable")
		p.advance(0.32)
		check(p.cue_frame()==-1,"static pose ends same time")
		p.restore_button.pressed.emit()
		check(p.current.points==160 and p.cue_frame()==-1 and p.cue_starts==initial+2,"restore second accepted receipt quiet")
		p.step_button.pressed.emit()
		check(p.current.key=="after" and p.cue_frame()==-1 and p.step_button.disabled,"last step quiet, no loop")
		p.reduce_button.toggled.emit(false)
		p.target_button.pressed.emit()
		check(p.cue_frame()==-1,"switch recipient does not replay")
	# Isolate each input guard with accepted-looking fields and no remembered key.
	var clean = PREVIEW.instantiate()
	root.add_child(clean)
	clean.set_process(false)
	var receipt:Dictionary = clean.cases[0].states[2].duplicate(true)
	clean._apply(receipt,true)
	check(clean.cue_frame()==-1 and clean.cue_starts==0,"cold reopen of cached accepted receipt stays quiet")
	var denied := receipt.duplicate(true)
	denied.ok=false
	var denied_view = PREVIEW.instantiate()
	root.add_child(denied_view)
	denied_view.set_process(false)
	denied_view._apply(denied)
	check(denied_view.cue_frame()==-1 and denied_view.cue_starts==0,"rejected receipt with stale optimistic metadata stays quiet")
	print("Godot checks: %d/%d" % [checks-failures,checks])
	quit(1 if failures else 0)
