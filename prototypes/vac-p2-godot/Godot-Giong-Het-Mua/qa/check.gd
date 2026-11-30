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
	var img:Image=p.ATLAS.get_image()
	for i in range(8):ck(img.get_region(Rect2i(i*24,0,24,24)).get_used_rect().has_area(),"nonempty frame %d" % i)
	for lane in range(2):
		var reduce:bool=lane==1
		p.motion_button.toggled.emit(reduce)
		var id:String=p.cases[lane].id
		var gold:int=p.current.gold
		var count:int=p.warnings
		ck(p.choice==id and p.current.season=="XUAN" and p.current.selectedOk and p.frame()==-1,"spring keeps chosen eligible seed")
		p.sow_button.pressed.emit()
		ck(p.current.key=="spring" and p.frame()==-1,"advance must reach boundary before request")
		p.calendar_button.pressed.emit()
		ck(p.choice==id and p.current.season=="HA" and not p.current.selectedOk and p.current.planted==null,"summer invalidates without auto-select or planting")
		ck(p.current.gold==gold and p.frame()==-1,"calendar alone doesn't charge or warn")
		p.pick_button.pressed.emit()
		ck(p.choice==id,"cannot use wrong fixture button before refusal")
		p.sow_button.pressed.emit()
		ck(p.current.key=="denied" and p.current.requested==id and not p.current.ok and p.current.outsideDue,"real season rejection")
		ck(p.current.gold==gold and p.current.planted==null and p.status.text.contains("không trừ vàng"),"decline leaves gold/plot")
		ck(p.warnings==count+1 and p.frame()==(3 if reduce else 0),"warn once only on authentic refusal")
		p.advance(0.37)
		ck(p.frame()==(3 if reduce else 4),"warning animation or static")
		p.advance(0.37)
		ck(p.frame()==-1,"warning finite")
		p._apply(p.current.duplicate(true))
		ck(p.frame()==-1 and p.warnings==count+1,"duplicate denial no second warning")
		p.load_button.pressed.emit()
		ck(p.frame()==-1 and p.choice==id and p.current.gold==gold,"reopen keeps stale choice but silent")
		p.calendar_button.pressed.emit()
		ck(p.current.key=="reload" and p.current.planted==null and p.frame()==-1,"loaded no implicit retry")
		p.sow_button.pressed.emit()
		ck(p.choice==id and p.current.planted==null and p.current.gold==gold,"no fallback before manual selection")
		p.pick_button.pressed.emit()
		ck(p.current.key=="pick" and p.choice=="CROP_01" and p.current.planted==null and p.current.gold==gold,"explicit rice selection not a purchase")
		p.sow_button.pressed.emit()
		ck(p.current.key=="accepted" and p.current.ok and p.current.planted=="CROP_01" and p.current.spent==2 and p.current.gold==gold-2,"explicit sow succeeds on same tile with exact debit")
		ck(p.frame()==-1 and p.warnings==count+1,"success doesn't play warning")
		p.calendar_button.pressed.emit()
		p.load_button.pressed.emit()
		ck(p.current.key=="final" and p.current.planted=="CROP_01" and p.frame()==-1,"reopen accepted plot no extra action")
		p.switch_button.pressed.emit()
		ck(p.current.key=="spring" and p.frame()==-1,"switch route no warning")
	var cold=fresh()
	var receipt:Dictionary=cold.cases[0].rows[2].duplicate(true)
	cold._apply(receipt,true)
	ck(cold.frame()==-1 and cold.warnings==0,"cold restoration of genuine denial never warns")
	var misc=fresh()
	var other:Dictionary=receipt.duplicate(true)
	other.outsideDue=false
	misc._apply(other)
	ck(misc.frame()==-1 and misc.warnings==0,"other denial never mislabelled as out of season")
	print("Godot checks: %d/%d" % [total-bad,total])
	quit(0 if bad==0 else 1)
