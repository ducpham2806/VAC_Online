extends SceneTree
const SCENE=preload("res://Preview.tscn")
var total:=0
var failed:=0
func _initialize()->void:
	call_deferred("run")
func ck(test:bool,label:String)->void:
	total+=1
	if not test:
		failed+=1
		print("FAIL ",label)
func run()->void:
	var p=SCENE.instantiate()
	root.add_child(p)
	p.set_process(false)
	ck(p.ATLAS.get_size()==Vector2(160,22),"atlas dimensions")
	ck(p.texture_filter==CanvasItem.TEXTURE_FILTER_NEAREST,"nearest raster")
	var tex:Image=p.ATLAS.get_image()
	for i in range(8):ck(tex.get_region(Rect2i(i*20,0,20,22)).get_used_rect().has_area(),"nonempty atlas frame")
	for lane in range(2):
		var first:=0 if lane==0 else 2
		var second:=2-first
		p.motion_button.toggled.emit(lane==1)
		ck(p.row_text(1)=="Phiếu #2" and p.frame(1)==-1,"held row unchanged")
		p.next_button.pressed.emit()
		ck(p.row_text(first)=="Còn 10:00" and p.frame(first)==(0 if lane==0 else 3),"first 10 minute clock")
		ck(p.remaining(second)==-1 and p.frame(second)==-1,"second has no timer until skipped")
		p.advance(0.25)
		ck(p.frame(first)==(2 if lane==0 else 3) and p.row_text(first)=="Còn 10:00","asset moves without advancing fixture-time")
		p.next_button.pressed.emit()
		ck(p.row_text(first)=="Còn 08:47" and p.row_text(second)=="Còn 10:00","distinct staggered timestamps")
		p.next_button.pressed.emit()
		ck(p.row_text(first)=="Còn 00:01" and p.row_text(second)=="Còn 01:14","ceiling at one millisecond before due")
		p.load_button.pressed.emit()
		ck(p.row_text(first)=="Còn 00:01" and p.row_text(second)=="Còn 01:14","reload does not reset or combine timers")
		p.refresh_button.pressed.emit()
		ck(p.status.text.contains("Chưa có") and p.row_text(first)=="Còn 00:01","real early refresh refused")
		p.next_button.pressed.emit()
		ck(p.row_text(first)=="Có thể làm mới" and p.frame(first)==-1 and p.current.board[first].id==null,"exact due, no local fill")
		ck(p.row_text(second)=="Còn 01:13" and p.frame(second)>=0,"other location still waiting")
		ck(p.next_button.disabled and not p.refresh_button.disabled,"only actual refresh offered now")
		p.next_button.pressed.emit()
		ck(p.current.board[first].id==null,"advance cannot impersonate a refresh")
		p.refresh_button.pressed.emit()
		ck(p.row_text(first)=="Phiếu #4" and p.frame(first)==-1 and p.current.board[second].id==null,"refresh fills only first ready slot")
		p.next_button.pressed.emit()
		ck(p.row_text(second)=="Còn 00:01","second approaching own deadline")
		p.next_button.pressed.emit()
		ck(p.row_text(second)=="Có thể làm mới" and p.current.board[second].id==null and p.frame(second)==-1,"second due but not filled")
		p.refresh_button.pressed.emit()
		ck(p.row_text(second)=="Phiếu #5" and p.row_text(1)=="Phiếu #2","refresh fills second and held order unchanged")
		p.next_button.pressed.emit()
		p.load_button.pressed.emit()
		ck(p.row_text(first)=="Phiếu #4" and p.row_text(second)=="Phiếu #5" and p.frame(first)==-1 and p.frame(second)==-1,"reopen retains loaded board with no timers")
		p.switch_button.pressed.emit()
		ck(p.step_index==0 and p.row_text(1)=="Phiếu #2","mirrored fixture starts fresh")
	print("Godot checks: %d/%d" % [total-failed,total])
	quit(0 if failed==0 else 1)
