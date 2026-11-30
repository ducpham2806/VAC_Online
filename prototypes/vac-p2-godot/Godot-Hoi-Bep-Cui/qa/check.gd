extends SceneTree
var checks:=0
var ok:=0
var layout:="wide"
func _initialize() -> void:call_deferred("run")
func check(out:bool,label:String) -> void:
	checks+=1
	if out:ok+=1
	else:push_error(label)
func run() -> void:
	var layout_env:=OS.get_environment("VAC_QA_LAYOUT")
	if layout_env=="compact":layout=layout_env
	root.size=Vector2i(844,390) if layout=="compact" else Vector2i(1280,720)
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
	var toggle:CheckButton=p.get_node_or_null("MotionToggle") as CheckButton
	check(toggle!=null,"scene has a real reduced-motion control")
	if toggle!=null:
		check(toggle.focus_mode==Control.FOCUS_ALL,"reduced-motion control takes keyboard focus")
		check(toggle.size.x>=194 and toggle.size.y>=52 and toggle.position.x+toggle.size.x<=696,"control stays within the logical canvas")
		var layout_scale:=minf(float(root.size.x)/float(root.content_scale_size.x),float(root.size.y)/float(root.content_scale_size.y))
		check(toggle.size.y*layout_scale>=44.0,"reduced-motion control keeps a 44px target under the logical aspect fit")
		var animated_status:="Đang nấu · hơi bếp đang bay"
		var text_width:=ThemeDB.fallback_font.get_string_size(animated_status,HORIZONTAL_ALIGNMENT_LEFT,-1,17).x
		check(36+text_width<toggle.position.x,"cooking status and toggle do not overlap")
		var recipe_width:=ThemeDB.fallback_font.get_string_size("Canh Cải Cá Rô · miền Trung",HORIZONTAL_ALIGNMENT_LEFT,-1,16).x
		check(36+recipe_width<toggle.position.x,"longest recipe name and toggle do not overlap")
		for route in range(2):
			p.start(route)
			toggle.button_pressed=true
			check(p.steam_frame()==-1 and not p.ready() and p.reduce_motion,"reduced-motion idle has no steam")
			p.next_button.pressed.emit()
			check(p.steam_frame()==-1 and not p.ready(),"denied cook still has no steam")
			p.next_button.pressed.emit()
			var original_due:int=p.ready_at
			var original_recipe:String=p.recipe
			check(p.steam_frame()==p.STILL_FRAME and p.status=="Đang nấu · hơi bếp tĩnh","accepted cook keeps a static visual and truthful text")
			p.auto_tick=true
			p._process(0.120)
			p.auto_tick=false
			check(p.clock_ms==120 and p.steam_frame()==p.STILL_FRAME,"clock advances while the frame is static")
			toggle.button_pressed=false
			check(p.steam_frame()==1 and p.status==animated_status and p.clock_ms==120 and p.ready_at==original_due and p.recipe==original_recipe,"animation resumes current phase without altering the batch")
			toggle.button_pressed=true
			p.next_button.pressed.emit()
			p.reopen_button.pressed.emit()
			check(toggle.button_pressed and p.steam_frame()==p.STILL_FRAME and p.recipe==original_recipe and p.ready_at==original_due,"reopen keeps the setting and accepted batch; rejected retry is harmless")
			p.next_button.pressed.emit()
			check(p.clock_ms==original_due-1 and p.steam_frame()==p.STILL_FRAME,"one millisecond before ready still shows the static indicator")
			p.auto_tick=true
			p._process(0.001)
			p.auto_tick=false
			check(p.clock_ms==original_due and p.ready() and p.steam_frame()==-1 and p.status=="Nấu xong · có thể nhận món","clock reaches the actual deadline with reduced motion")
			p.next_button.pressed.emit()
			p.reopen_button.pressed.emit()
			check(p.ready() and p.steam_frame()==-1 and toggle.button_pressed,"reopen finished meal keeps no stale effect")
			p.next_button.pressed.emit()
			p.next_button.pressed.emit()
			check(p.recipe=="" and p.steam_frame()==-1 and p.status=="Bếp nghỉ · không có hơi","collect once and reject duplicate; no stale effect")
			p.get_node("SwitchRecipe").pressed.emit()
			check(p.route==1-route and toggle.button_pressed and p.steam_frame()==-1,"switching recipe keeps preference, not the steam")
			toggle.button_pressed=false
	print("layout: ",layout,"; window: ",root.size,"; logical: ",root.content_scale_size)
	var img:Image=p.STEAM.get_image()
	check(img.get_size()==Vector2i(192,28),"8 x 24x28 atlas")
	for frame in range(8):
		check(img.get_region(Rect2i(frame*24,0,24,28)).get_used_rect().has_area(),"frame contains visible alpha")
	print("Godot checks: ",ok,"/",checks)
	quit(0 if ok==checks else 1)
