extends SceneTree

const COLORS:=[["a86b00","ffd166","fff3b0"],["6b4a32","a97b4f","c99e67"]]
var passed:=0
var failed:=0

func _initialize()->void:
	call_deferred("_test")

func check(ok:bool,name:String)->void:
	passed+=int(ok)
	failed+=int(not ok)
	print(("PASS " if ok else "FAIL ")+name)

func _test()->void:
	var scene:=load(ProjectSettings.get_setting("application/run/main_scene")) as PackedScene
	var sampled:Array=[]
	var out:=OS.get_environment("VAC_SOW_OUTPUT")
	for row in range(2):
		var demo:=scene.instantiate()
		root.add_child(demo)
		var cfg:Dictionary=demo.samples[row]
		var steps:Array=cfg.receipts
		var id:String=steps[1].tileId
		var other:String=steps[3].tileId
		var fx:Node2D=demo.effects[id]
		var bx:Node2D=demo.effects[other]
		check(not fx.active and not bx.active and not demo.grains[id].visible,"blank plots silent on start")
		var palette:=FileAccess.get_file_as_string("res://qa/vac_base.gpl").to_lower()
		for j in range(2):
			var frame:Image=(fx.SEED if j==0 else fx.DUST).get_image()
			var allowed:=true
			var matchset:Dictionary={}
			for y in range(frame.get_height()):
				for x in range(frame.get_width()):
					var pixel:=frame.get_pixel(x,y)
					if pixel.a8!=0:
						allowed=allowed and pixel.a8==255 and pixel.to_html(false) in COLORS[j] and ("#"+pixel.to_html(false)) in palette
						matchset[pixel.to_html(false)]=true
			check(allowed and frame.get_size()==Vector2i(5,5) and matchset.size()==3,"two 5px editable shapes use exact palette"+str(j))
			if row==0 and not out.is_empty():
				frame.save_png(out.path_join("seed-native.png" if j==0 else "dust-native.png"))
		check(not demo.accept(steps[0]) and not fx.active and not bx.active,"unopened field yields no sow cue")
		check(demo.accept(steps[1]) and fx.active and not bx.active and demo.grains[id].visible and
			demo.grains[id].texture.resource_path=="res://generated/CROP_01_0.png","first accepted crop only shows actual rice seedling")
		fx.set_process(false)
		var seed_y:Array[int]=[]
		var dust_y:Array[int]=[]
		for tick in range(8):
			var pts:Array[Vector3i]=fx.points(tick)
			var seeds:=pts.filter(func(p:Vector3i)->bool: return p.z==0)
			var dust:=pts.filter(func(p:Vector3i)->bool: return p.z==1)
			var inside:=pts.all(func(p:Vector3i)->bool:return p.x>=-13 and p.x<=13)
			check(fx.phase==tick and fx.active and inside and not pts.is_empty(),"fixed integer pixel tick %02d in own plot"%tick)
			if not seeds.is_empty():
				seed_y.append(seeds[0].y)
			if not dust.is_empty():
				dust_y.append(dust[0].y)
			if row==0:
				var positions:Array=[]
				for p in pts:
					positions.append([p.x,p.y,p.z])
				sampled.append(positions)
			if tick<7:
				fx.advance(1.0/12.0)
		check(seed_y==[-16,-12,-7,-2] and dust_y==[0,-3,-5,-6,-5,-2],"seeds fall and dust rises then drops")
		check(not demo.accept(steps[2]) and fx.phase==7,"occupied rejection does not trigger or rewind")
		check(not demo.accept(steps[1]) and fx.phase==7,"duplicate accepted receipt cannot rewind")
		check(demo.accept(steps[3]) and bx.active and demo.grains[other].texture.resource_path=="res://generated/CROP_02_0.png","second plot starts actual Rau Muống sprite")
		var anchor:=fx.global_position
		demo.field.position+=Vector2(19,-7)
		check(fx.global_position-anchor==Vector2(19,-7),"cue follows moving plot")
		fx.advance(1.0/12.0)
		check(not fx.active and not fx.is_processing() and bx.active,"first expires independently")
		await create_timer(0.74).timeout
		check(not bx.active and not bx.is_processing(),"native second one-shot expires")
		root.remove_child(demo)
		demo.free()
	var restored:=scene.instantiate()
	root.add_child(restored)
	var data:Dictionary=restored.samples[0]
	restored.restore_demo_snapshot(data.loaded)
	check(restored.effects.values().all(func(v:Node2D)->bool:return not v.active) and restored.accepted.is_empty()
		and restored.grains.values().all(func(v:Sprite2D)->bool:return v.visible),"restored planted art does not synthesize sow receipts or play effects")
	root.remove_child(restored)
	restored.free()
	var user:=scene.instantiate()
	root.add_child(user)
	var original:String=data.plotIds[0]
	user.start.pressed.emit()
	check(not user.effects[original].active and user.step_idx==1,"button reads first engine rejection sample")
	user.start.pressed.emit()
	check(user.effects[original].active and user.step_idx==2,"button reads next acceptance sample")
	root.remove_child(user)
	user.free()
	if not out.is_empty():
		var stream:=FileAccess.open(out.path_join("positions.json"),FileAccess.WRITE)
		if stream==null: failed+=1
		else: stream.store_string(JSON.stringify(sampled)+"\n")
	print("RESULT %d/%d" % [passed,passed+failed])
	quit(int(failed!=0))
