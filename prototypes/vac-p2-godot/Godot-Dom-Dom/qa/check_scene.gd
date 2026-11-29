extends SceneTree
var passed := 0
var failed := 0

func _initialize() -> void:
	call_deferred("_test")

func req(ok: bool, text: String) -> void:
	print(("PASS " if ok else "FAIL ") + text)
	if ok: passed+=1
	else: failed+=1

func _test() -> void:
	var world := (load("res://Preview.tscn") as PackedScene).instantiate()
	root.add_child(world)
	var base := world.get_node("Landscape")
	var fire := base.get_node("DomDom")
	var toggle := world.get_node("Toggle") as Button
	req(fire.enabled and fire.visible and fire.is_processing(),"actual Godot scene enabled")
	req(fire.LIGHT.get_size()==Vector2(8,8) and fire.texture_filter==CanvasItem.TEXTURE_FILTER_NEAREST,"8×8 source texture and nearest")
	req(base.GRASS.resource_path=="res://pinned/tile_grass_xuan.png" and base.TREE.resource_path=="res://pinned/tree_0.png","authentic grass and sacred-tree inputs")
	req(base.TREE.get_size()==Vector2(96,112) and base.scale==Vector2(3,3),"authentic tree dimensions and uniform nearest scene scaling")
	req(world.find_children("*","CollisionObject2D",true,false).is_empty(),"no collisions; visual-only node")
	req(fire.COUNT==9 and fire.CYCLE==48 and is_equal_approx(fire.STEP*fire.CYCLE,4.0),"nine lights, fixed four-second cycle")
	fire.set_process(false)
	var before0: Dictionary=fire.light_at(0)
	var before1: Dictionary=fire.light_at(1)
	req(absf(before0.alpha-before1.alpha)>0.1,"adjacent local lights have different pulse phases")
	fire.advance(fire.STEP/2.0)
	req(fire.phase==0,"substep preserves phase")
	fire.advance(fire.STEP/2.0)
	req(fire.phase==1,"two half steps advance once")
	toggle.pressed.emit()
	req(not fire.enabled and not fire.visible and not fire.is_processing(),"preview toggle stops visual and native process")
	fire.advance(1.0)
	await create_timer(.12).timeout
	req(fire.phase==1,"disabled stays frozen")
	toggle.pressed.emit()
	req(fire.enabled and fire.is_processing() and fire.phase==1,"reenable does not reset phase")
	await create_timer(.12).timeout
	req(fire.phase>1,"native process ticks after resume")
	fire.set_process(false)
	fire.advance(0.0)
	fire.advance(-5)
	fire.advance(INF)
	req(fire.phase>1,"invalid deltas ignored")
	fire.advance(fire.STEP*(48-fire.phase))
	req(fire.phase==0,"round trip to exact phase zero")
	var captured:Array=[]
	var locations:Dictionary={}
	var all_inside:=true
	var no_overlap:=true
	var gentle:=true
	var visible:=true
	var changes:=false
	var values:Array=[]
	for step in range(fire.CYCLE):
		var aframe:Array=[]
		for i in range(fire.COUNT):
			var bead:Dictionary=fire.light_at(i)
			var pt:Vector2=bead.point
			var a:float=bead.alpha
			if not (pt.x>=0 and pt.y>=0 and pt.x+8<=160 and pt.y+8<=112 and pt==pt.round()):
				all_inside=false
			if a<0.179 or a>0.751:
				visible=false
			if step>0 and absf(a-values[i])>0.040:
				gentle=false
			if step==0: values.append(a)
			else: values[i]=a
			if i==0: locations[pt]=true
			for earlier in aframe:
				if absf(pt.x-earlier[0])<8 and absf(pt.y-earlier[1])<8:
					no_overlap=false
			aframe.append([int(pt.x),int(pt.y),a])
		captured.append(aframe)
		fire.advance(fire.STEP)
	for i in range(fire.COUNT):
		if absf(captured[47][i][2]-captured[0][i][2])>0.040: gentle=false
		if absf(captured[0][i][2]-captured[24][i][2])>0.1: changes=true
	req(all_inside,"integer positions stay inside layout")
	req(no_overlap,"pixels stay legible: 8×8 glyph boxes never overlap")
	req(visible,"no blackout or glaring brightness")
	req(gentle,"no abrupt brightness step including loop seam")
	req(changes,"different halves of pulse cycle")
	req(locations.size()>=20,"fireflies actually drift")
	req(fire.phase==0 and fire.light_at(0)==before0 and fire.light_at(1)==before1,"whole period exactly restores position and alpha")
	var im:=Image.new()
	req(im.load_svg_from_string(FileAccess.get_file_as_string("res://asset/dom_dom_8x8.svg"))==OK and im.get_size()==Vector2i(8,8),"native SVG decoder")
	req(im.get_pixel(0,0).a==0.0 and im.get_pixel(3,3).a==1.0,"true alpha artwork")
	var dir:=OS.get_environment("VAC_ART_QA_DIR")
	req(not dir.is_empty() and im.save_png(dir.path_join("dom_dom.png"))==OK,"export actual decoded art")
	var file:=FileAccess.open(dir.path_join("frames.json"),FileAccess.WRITE)
	req(file!=null,"export actual coordinate/light cycle")
	if file!=null:
		file.store_string(JSON.stringify({"frames":captured,"tint":"#52617A"}))
		file.close()
	print("Godot AR-31 fireflies: %d/%d" % [passed,passed+failed])
	quit(0 if passed==26 and failed==0 else 1)
