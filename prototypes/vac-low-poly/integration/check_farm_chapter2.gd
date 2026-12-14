extends "./check_farm_bundle.gd"

func _progress(view: CanvasLayer, count: int) -> void:
	for index in view.snapshot.groups.size():
		if view.snapshot.groups[index].name == "Gia Phả":
			view.group_select.select(index)
			view.group_select.item_selected.emit(index)
			break
	await process_frame
	_check(view.snapshot.chapter2.done == count and ("%d/2 mục tiêu" % count) in view.detail.text,
		"Chapter progress %d/2" % count)
	_check("Vét bùn" in view.detail.text and "Bón bùn" in view.detail.text,
		"Both objective counters are visible")
	_check(root.get_visible_rect().encloses(view.close.get_global_rect()), "Actions fit viewport")

func _run() -> void:
	var host = INTEGRATION.instantiate()
	root.add_child(host)
	await process_frame
	var key := "%dx%d" % [root.size.x, root.size.y]
	if not await _open_work(host):
		_finish(key, "CHAPTER2")
		return
	var view = host.work_view
	if not view.snapshot.has("chapter2"):
		_check(false, "Requires VAC_P2_WORK_FIXTURE=chapter2")
		_finish(key, "CHAPTER2")
		return
	_check(not _select(view, "chapter:2"), "No early claim")
	for id in ["repair:HOUSE", "path:EMP", "water:P6_7", "harvest:P5_7", "chapter:1", "plant:P7_7:CROP_01"]:
		await _job(view, id)
	await _progress(view, 0)
	await _job(view, "dredge")
	await _progress(view, 1)
	_check(not _select(view, "path:2:EMP"), "Choice locked at 1/2")
	await _capture(key + "-chapter-progress.png")
	await _job(view, "mud:P7_7")
	await _progress(view, 2)
	_check(not _select(view, "chapter:2"), "Requires a new choice")
	_check("Biếu" in view.job_select.text and "🤝" not in view.job_select.text, "Web-safe choice label")
	await _capture(key + "-chapter-choice.png")
	await _job(view, "path:2:PRAG")
	var gold := int(view.snapshot.gold)
	var gems := int(view.snapshot.gems)
	_press(view.close)
	await process_frame
	if not await _open_work(host):
		_finish(key, "CHAPTER2")
		return
	view = host.work_view
	await _job(view, "chapter:2")
	await _progress(view, 2)
	_check(view.snapshot.gold == gold + 1250 and view.snapshot.gems == gems + 20, "Correct PRAG reward")
	_check(view.snapshot.chapter2.claimed and not _select(view, "chapter:2") and not view.run.visible, "Claimed once")
	await _capture(key + "-chapter-reward.png")
	_finish(key, "CHAPTER2")
