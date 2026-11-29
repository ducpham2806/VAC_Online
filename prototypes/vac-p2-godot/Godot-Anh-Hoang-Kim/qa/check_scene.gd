extends SceneTree
var total := 0
var bad := 0
var frames: Array[int] = []
func _initialize() -> void:
	call_deferred("_test")

func verify(good: bool, title: String) -> void:
	total += 1
	print(("PASS " if good else "FAIL ") + title)
	if not good:
		bad += 1

func _test() -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://TrangThai.json"))
	var scene := load("res://asset/AnhHoangKim.tscn") as PackedScene
	var burst := scene.instantiate() as AnimatedSprite2D
	root.add_child(burst)
	verify(not burst.visible and not burst.is_playing(), "idle by default")
	verify(burst.offset == Vector2(0,-13) and burst.texture_filter == CanvasItem.TEXTURE_FILTER_NEAREST, "anchor 16,29 and nearest")
	verify(burst.sprite_frames.get_frame_count("burst") == 4 and not burst.sprite_frames.get_animation_loop("burst") and burst.sprite_frames.get_animation_speed("burst") == 8.0, "4 native frames, 8 fps, no loop")
	for k in ["ordinary","stable","rejected","collected","differentTile","bulk"]:
		verify(not burst.call("play_for",data[k],data.target) and not burst.visible, "ignore actual engine "+k)
	for input in [null,{},[{},null],[{"kind":"golden","tileId":4}],[{"kind":"Golden","tileId":data.target}],[{"kind":3,"tileId":data.target}]]:
		verify(not burst.call("play_for",input,data.target) and not burst.visible, "ignore malformed event")
	verify(not burst.call("play_for",data.golden,"") and not burst.call("play_for",data.golden,null),"requires valid target")
	burst.frame_changed.connect(func(): frames.append(burst.frame))
	verify(burst.call("play_for",data.golden,data.target) and burst.visible and burst.is_playing() and burst.frame == 0,"matching event starts visible at frame zero")
	verify(not burst.call("play_for",data.golden,data.target), "does not restart while playing")
	await create_timer(.72).timeout
	verify(frames == [1,2,3], "actual ordered frame changes once")
	verify(not burst.visible and not burst.is_playing(), "hides after one-shot")
	verify(not burst.call("play_for",data.stable,data.target) and not burst.visible,"reload does not replay an unchanged snapshot")
	var view := (load("res://Preview.tscn") as PackedScene).instantiate()
	root.add_child(view)
	await process_frame
	var gold := view.get_node("Golden") as AnimatedSprite2D
	var ordinary := view.get_node("Ordinary") as AnimatedSprite2D
	verify(gold.visible and gold.is_playing() and not ordinary.visible,"normal F5 entry shows only golden comparison")
	await create_timer(.60).timeout
	(view.get_node("Replay") as Button).pressed.emit()
	verify(gold.visible and gold.is_playing() and not ordinary.visible,"isolated preview button replays only the valid sample")
	verify(view.find_children("*","CollisionObject2D",true,false).is_empty(),"no collider or world action")
	var dir := OS.get_environment("VAC_ART_QA_DIR")
	for f in range(4):
		var im := Image.new()
		var file := "anh_hoang_kim_0%d" % (f+1)
		verify(im.load_svg_from_string(FileAccess.get_file_as_string("res://asset/"+file+".svg")) == OK and im.get_size() == Vector2i(32,32),"Godot decoder "+file)
		verify(im.get_pixel(0,0).a == 0 and im.get_used_rect().has_area(),"true alpha and nonempty spark "+file)
		verify(burst.sprite_frames.get_frame_texture("burst",f).get_size() == Vector2(32,32),"imported resource "+file)
		verify(not dir.is_empty() and im.save_png(dir.path_join(file+".png")) == OK,"write exact decoded png "+file)
	print("Godot art + event/playback: %d/%d" % [total-bad,total])
	quit(0 if bad == 0 else 1)
