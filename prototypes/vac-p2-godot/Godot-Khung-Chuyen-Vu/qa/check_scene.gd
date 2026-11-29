extends SceneTree

const State := preload("res://farm_probe_state.gd")
var passed := 0
var failed := 0

func _initialize() -> void:
	call_deferred("_test")

func require(ok: bool, label: String) -> void:
	passed += int(ok)
	failed += int(not ok)
	print(("PASS " if ok else "FAIL ") + label)

func _test() -> void:
	var path := OS.get_environment("VAC_STAGE_JSON")
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not parsed is Dictionary or not parsed.get("rows") is Array or parsed.rows.size() != 4:
		push_error("Missing exact TypeScript stage fixture.")
		quit(1)
		return
	require(parsed.cuts == [0.25,0.6], "TS fixture uses pinned 25/60 stage cuts")
	var scene := load(ProjectSettings.get_setting("application/run/main_scene")) as PackedScene
	for row: Dictionary in parsed.rows:
		var crop := row.cropId as String
		var prefix := "%s/%s/wet=%s" % [crop,row.where,str(row.wet)]
		var plot := scene.instantiate() as Area2D
		root.add_child(plot)
		var actual_crop := plot.get_node("Rice") as Sprite2D
		var wet := plot.get_node("WetSoil") as Sprite2D
		var expected_frames: Array[Texture2D] = []
		for stage in range(4):
			expected_frames.append(load("res://generated/%s_%d.png" % [crop,stage]))
		require(expected_frames.all(func(tex:Texture2D) -> bool: return tex != null and tex.get_size() == Vector2(32,48)), prefix+" four exact imported 32×48 assets")
		var probe := State.new()
		for sample: Dictionary in row.samples:
			probe.receive({"state":{"tiles":[row.tile]},"serverNow":sample.at,"clockRate":0,"growthCuts":parsed.cuts})
			var current: Dictionary = probe.tile(row.tile.id)
			var stage := probe.stage(current)
			var label := prefix + " " + str(int(sample.at)-int(row.tile.plantedAt))
			require(stage == int(sample.stage) and probe.now() == float(sample.at), label+" time/four-stage parity")
			plot.call("render",stage,current.watered,false,expected_frames)
			require(actual_crop.visible and actual_crop.texture.resource_path == "res://generated/%s.png" % sample.frame and wet.visible == row.wet, label+" native bound texture/soil")
		var finish: Dictionary = row.samples.back()
		probe.receive({"state":{"tiles":[row.after]},"serverNow":finish.at,"clockRate":0,"growthCuts":parsed.cuts})
		var empty: Dictionary = probe.tile(row.tile.id)
		plot.call("render",probe.stage(empty),empty.watered,false,expected_frames)
		require(probe.stage(empty) == -1 and not actual_crop.visible and not wet.visible, prefix+" harvested crop texture hidden on empty dry soil")
		root.remove_child(plot)
		plot.free()
	print("RESULT %d/%d" % [passed, passed+failed])
	quit(int(failed != 0))
