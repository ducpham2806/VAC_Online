extends SceneTree

var total := 0
var passed := 0

func _initialize() -> void:
	call_deferred("_run")

func check(ok: bool, claim: String) -> void:
	total += 1
	if ok:
		passed += 1
	print("%s %s" % ["PASS" if ok else "FAIL",claim])

func _run() -> void:
	var compact := OS.get_environment("VAC_HELD_VIEW") == "compact"
	root.size = Vector2i(844,390) if compact else Vector2i(1280,720)
	var p: Control = load("res://Preview.tscn").instantiate()
	root.add_child(p)
	await process_frame
	await process_frame
	var meter: Label = p.get_node("Content/Meter")
	var status: Label = p.get_node("Content/Status")
	var stock: Label = p.get_node("Content/Buckets")
	var receipt: Label = p.get_node("Content/Receipt")
	var next: Button = p.get_node("Content/Controls/Next")
	var load_again: Button = p.get_node("Content/Controls/Load")
	var other: Button = p.get_node("Content/Controls/Other")
	var reduced: CheckButton = p.get_node("Content/Controls/Reduced")
	check(p.rows.size() == 2, "two fixture lanes")
	check(Rect2(Vector2.ZERO,root.get_visible_rect().size).encloses(p.get_node("Content").get_global_rect()),"responsive player bounds")
	check([next,load_again,other,reduced].all(func(n): return n.size.y >= 44 and n.focus_mode == Control.FOCUS_ALL),"four accessible-size focusable controls")
	for idx in 2:
		reduced.button_pressed = idx == 1
		var row: Dictionary = p.rows[idx]
		var old_id := int(row.heldId)
		check(p.lane == idx and p.step == 0 and "có thể gieo" in meter.text,"starts lane in original spring")
		check("#%d" % old_id in status.text and "Chưa đủ hàng" in status.text and receipt.text.is_empty(),"spring held, no rewards")
		next.pressed.emit()
		check("không đúng mùa" in meter.text and "#%d" % old_id in status.text and "Chưa đủ hàng" in status.text,"blocked sow does not erase held order")
		next.pressed.emit()
		check("0/%d" % int(row.steps[2].required) in stock.text and receipt.text.is_empty(),"1ms before harvest still short")
		next.pressed.emit()
		check("không đúng mùa" in meter.text and "Đủ hàng, có thể giao" in status.text,"old crop can fulfill order without new sow")
		check("%d/%d" % [int(row.steps[3].oldStock),int(row.steps[3].required)] in stock.text and receipt.text.is_empty(),"actual stock, not already paid")
		load_again.pressed.emit()
		check("Đủ hàng, có thể giao" in status.text and receipt.text.is_empty(),"reopen preserves readiness without payout")
		next.pressed.emit()
		check("Đơn tiếp theo #%d" % int(row.steps[4].activeId) in status.text and str(row.steps[4].requestedName) in status.text,"actual replacement order")
		check("+%d vàng" % int(row.steps[4].payout) in receipt.text and "#%d" % old_id in receipt.text and "Vàng: %d" % int(row.steps[4].balance) in stock.text,"only accepted receipt and actual gold")
		check((p.remaining == 0.0) == (idx == 1),"motion setting operates on acceptance")
		p._process(1.3)
		check(receipt.text.is_empty() == (idx == 0),"regular expires; reduced remains static")
		load_again.pressed.emit()
		check(receipt.text.is_empty() and "Đơn tiếp theo" in status.text and "Vàng: %d" % int(row.steps[4].balance) in stock.text,"reopening preserves balance and no payout replay")
		next.pressed.emit()
		check(receipt.text.is_empty() and next.disabled and "Vàng: %d" % int(row.steps[5].balance) in stock.text,"refused following delivery never repays")
		other.pressed.emit()
	print("RESULT %d/%d · %s" % [passed,total,"compact" if compact else "wide"])
	quit(0 if passed == total else 1)
