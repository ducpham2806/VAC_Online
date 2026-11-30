extends SceneTree

var found := 0
var total := 0

func _initialize() -> void:
	call_deferred("run")

func check(ok: bool, label: String) -> void:
	total += 1
	found += int(ok)
	print("PASS " if ok else "FAIL ", label)

func load_frames(fixture_root: String, arm: String) -> Array[Texture2D]:
	var frames: Array[Texture2D] = []
	for stage in range(4):
		var image := Image.load_from_file(fixture_root.path_join(arm).path_join("%d.png" % stage))
		if image == null or image.get_size() != Vector2i(48, 48):
			return []
		image.convert(Image.FORMAT_RGBA8)
		frames.append(ImageTexture.create_from_image(image))
	return frames

func rgba_equal(a: Texture2D, b: Texture2D) -> bool:
	var left := a.get_image()
	var right := b.get_image()
	left.convert(Image.FORMAT_RGBA8)
	right.convert(Image.FORMAT_RGBA8)
	return left.get_size() == right.get_size() and left.get_data() == right.get_data()

func below(sprite: Sprite2D, bounds: Rect2i) -> Vector2:
	var local_point := sprite.offset + Vector2(bounds.position.x + bounds.size.x / 2.0, bounds.end.y)
	return sprite.to_global(local_point)

func run() -> void:
	var env_path := OS.get_environment("VAC_COMPARE_FIXTURES")
	var dims := OS.get_environment("VAC_COMPARE_LAYOUT")
	var mode := OS.get_environment("VAC_COMPARE_CONTROL")
	if dims not in ["wide", "compact"] or not env_path.is_absolute_path() or mode not in ["", "keep_old_mature", "shift_draft"]:
		push_error("Invalid detached fixture inputs")
		quit(2)
		return
	var before := load_frames(env_path, "before")
	var after := load_frames(env_path, "after")
	if before.size() != 4 or after.size() != 4:
		push_error("Missing exact before/after fixtures")
		quit(2)
		return
	var viewport := SubViewport.new()
	var selected_size := Vector2i(1280, 720) if dims == "wide" else Vector2i(844, 390)
	viewport.size = selected_size
	root.add_child(viewport)
	var packed := load("res://estate_map.tscn") as PackedScene
	var estate := packed.instantiate() as Node2D
	viewport.add_child(estate)
	var plot := estate.get_node("RicePlot")
	var crop := plot.get_node("Rice") as Sprite2D
	var soil := plot.get_node("WetSoil") as Sprite2D
	var outline := plot.get_node("Outline") as Line2D
	var start_soil := soil.texture
	var start_material := crop.material as ShaderMaterial
	var start_phase: float = start_material.get_shader_parameter("phase")
	var original_hit: Rect2 = plot.world_area()
	var original_offset := crop.offset
	var original_binding: Array[Texture2D] = plot.growth_textures.duplicate()
	var initial := Vector2(336, 226)
	check(viewport.size == selected_size, "requested headless viewport attached")
	check(estate.scene_file_path == "res://estate_map.tscn" and plot.scene_file_path == "res://rice_plot.tscn", "actual authored estate and plot scenes")
	check(plot.global_position == initial and plot.hits(initial), "authored footprint and placement")
	check(crop.global_position == initial + Vector2(0, 15) and original_offset == Vector2(-16, -48) and not crop.centered, "authored Sprite2D transform")
	check(crop.material == start_material and is_equal_approx(start_phase, initial.x * 0.03 + initial.y * 0.017), "authored wind phase retained")
	check(estate.texture_filter == CanvasItem.TEXTURE_FILTER_NEAREST, "authored nearest sampler")
	plot.render(-1, false, false, [])
	check(not crop.visible and not soil.visible and not outline.visible, "empty render clears crop, water and selection")

	for arm in ["before", "after"]:
		var expected := before if arm == "before" else after
		var input: Array[Texture2D] = expected.duplicate()
		if arm == "after" and mode == "keep_old_mature":
			input[3] = before[3]
		if arm == "after" and mode == "shift_draft":
			crop.offset.x += 1.0
		for stage in range(4):
			var is_wet := stage >= 2
			var is_selected := stage == 2
			plot.render(stage, is_wet, is_selected, input)
			var condition := crop.visible and crop.texture == expected[stage] and rgba_equal(crop.texture, expected[stage])
			check(condition, "%s %d uses exact 48px texture via actual plot" % [arm, stage])
			check(soil.visible == is_wet and outline.visible == is_selected and soil.texture == start_soil, "%s %d preserves wet/selection and soil texture" % [arm, stage])
			var box := crop.texture.get_image().get_used_rect()
			var foot := below(crop, box)
			check(box.end.y == 48 and foot.y == initial.y + 15.0 and crop.offset == original_offset, "%s %d preserves authored offset and world ground y" % [arm, stage])
			if stage >= 2:
				print("GEOMETRY %s stage=%d alpha_rect=%s world_bottom_center=%s soil_center=%s" % [arm, stage, box, foot, initial])
		check(plot.world_area() == original_hit and plot.growth_textures == original_binding and crop.material == start_material, "%s does not write hit box, defaults or material" % arm)
		plot.render(-1, false, false, input)
		check(not crop.visible and not soil.visible and not outline.visible, "%s empty clears all three displays" % arm)

	var none: Array[Texture2D] = []
	crop.offset = original_offset
	plot.render(3, true, true, none)
	check(crop.texture == original_binding[3] and crop.visible and soil.visible and outline.visible, "control without added frames uses exact original configured art")
	plot.render(-1, false, false, none)
	check(not crop.visible and not soil.visible and not outline.visible, "control remove crop restores dry unselected plot")
	print("ESTATE_BINDING %s %d/%d" % [dims, found, total])
	viewport.queue_free()
	await process_frame
	quit(0 if found == total else 1)
