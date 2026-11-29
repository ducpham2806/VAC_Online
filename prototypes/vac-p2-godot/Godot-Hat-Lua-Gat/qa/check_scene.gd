extends SceneTree

const KNOWN := ["a86b00","ffb703","fff3b0"]
var passed:=0
var failed:=0

func _initialize()->void:
	call_deferred("_test")

func req(ok:bool,name:String)->void:
	passed+=int(ok)
	failed+=int(not ok)
	print(("PASS " if ok else "FAIL ")+name)

func _test()->void:
	var captured: Array = []
	var exports := OS.get_environment("VAC_GRAIN_OUTPUT")
	var scene := load(ProjectSettings.get_setting("application/run/main_scene")) as PackedScene
	for row in range(2):
		var demo:=scene.instantiate()
		root.add_child(demo)
		var cfg:Dictionary=demo.samples[row]
		var hits: Array = cfg.receipts
		var target:String=hits[1].tileId
		var other:String=hits[3].tileId
		var first:Node2D=demo.effects[target]
		var second:Node2D=demo.effects[other]
		req(not first.active and not second.active,"both plots idle on entry")
		req(first.GRAIN.get_size()==Vector2(6,6) and first.texture_filter==CanvasItem.TEXTURE_FILTER_NEAREST,"exact 6px nearest grain")
		var tex:Image=first.GRAIN.get_image()
		if row==0 and not exports.is_empty():
			tex.save_png(exports.path_join("grain-native.png"))
		var colors := {}
		var opaque := true
		var source_palette:=FileAccess.get_file_as_string("res://qa/vac_base.gpl").to_lower()
		for y in range(6):
			for x in range(6):
				var p := tex.get_pixel(x,y)
				if p.a8==0:
					continue
				if p.a8!=255 or not p.to_html(false) in KNOWN or not ("#"+p.to_html(false)) in source_palette:
					opaque=false
				colors[p.to_html(false)]=true
		req(opaque and colors.size()==3,"three stock warm colors and binary alpha")
		req(not demo.accept(hits[0]) and not first.active and demo.grains[target].visible and not second.active,"too early does not clear crop or trigger")
		req(not demo.accept({"serial":7,"source":"WATER","tileId":target,"ok":true}),"different action cannot trigger harvest")
		req(not demo.accept({"serial":8,"source":"HARVEST","tileId":"unknown","ok":true}),"unknown plot cannot trigger harvest")
		req(demo.accept(hits[1]) and first.active and not demo.grains[target].visible and not second.active and demo.grains[other].visible,"stock engine success shows only correct plot")
		first.set_process(false)
		for tick in range(8):
			var positions:Array[Vector2i]=first.points(tick)
			if row==0:
				var image_row: Array = []
				for p in positions:
					image_row.append([p.x,p.y])
				captured.append(image_row)
			var inside:=positions.all(func(p:Vector2i)->bool: return p.x>=-13 and p.x<=13)
			req(first.active and first.phase==tick and positions.size()==(2 if tick==7 else 3) and inside,"phase %02d in own plot" % tick)
			if tick < 7:
				first.advance(1.0/12.0)
		var pos:=first.global_position
		demo.field.position+=Vector2(19,-7)
		req(first.global_position-pos==Vector2(19,-7),"grain root tracks parent exactly")
		req(not demo.accept(hits[2]) and first.phase==7,"receipt from repeat harvest fails and does not rewind")
		req(not demo.accept(hits[1]) and first.phase==7,"repeat successful receipt rejected")
		req(demo.accept(hits[3]) and second.active and second.phase==0 and first.phase==7 and not demo.grains[other].visible,"other accepted plot starts independent phase")
		first.advance(1.0/12.0)
		req(not first.active and not first.is_processing() and second.active,"one-shot ends without taking other plot down")
		await create_timer(.74).timeout
		req(not second.active and not second.is_processing(),"other effect's natural preview timer finishes")
		root.remove_child(demo)
		demo.free()
	var sample:=scene.instantiate()
	root.add_child(sample)
	var ids:Array=sample.samples[0].plotIds
	sample.start.pressed.emit()
	req(not sample.effects[ids[0]].active and sample.step_idx==1,"button uses actual early sample")
	sample.start.pressed.emit()
	req(sample.effects[ids[0]].active and not sample.effects[ids[1]].active,"button advances to actual acceptance sample")
	sample.start.pressed.emit()
	sample.start.pressed.emit()
	sample.start.pressed.emit()
	req(sample.step_idx==0 and not sample.effects[ids[0]].active and not sample.effects[ids[1]].active
		and sample.grains[ids[0]].visible and sample.grains[ids[1]].visible,"fast reset clears both pending effects")
	if not exports.is_empty():
		var stream:=FileAccess.open(exports.path_join("positions.json"),FileAccess.WRITE)
		if stream!=null:
			stream.store_string(JSON.stringify(captured)+"\n")
		else:
			failed+=1
	root.remove_child(sample)
	sample.free()
	print("RESULT %d/%d" % [passed,passed+failed])
	quit(int(failed!=0))
