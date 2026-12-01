extends "./check_farm_inventory.gd"

# Dispatch the connected control signals without a rendered pointer.
func _press(button: Button) -> void:
	var available := button.is_visible_in_tree() and not button.disabled
	_check(available, "Control available: " + button.text)
	if available:
		button.pressed.emit()

func _run() -> void:
	var host = INTEGRATION.instantiate()
	root.add_child(host)
	await process_frame
	var listener := TCPServer.new()
	var port := OS.get_environment("VAC_P2_EGGS_PORT")
	var started := listener.listen(0, "127.0.0.1")
	_check(started == OK, "Loopback listener opened")
	if started == OK:
		await _exercise(host, listener, port)
	listener.stop()
	OS.set_environment("VAC_P2_EGGS_PORT", port)
	_finish("button signals + loopback", "FARM_INVENTORY_LIFECYCLE")

func _held_request(listener: TCPServer) -> StreamPeerTCP:
	var deadline := Time.get_ticks_msec() + 2500
	var peer: StreamPeerTCP
	var headers := ""
	while Time.get_ticks_msec() < deadline:
		if peer == null and listener.is_connection_available():
			peer = listener.take_connection()
		if peer != null:
			peer.poll()
			var available := peer.get_available_bytes()
			if available > 0:
				headers += peer.get_utf8_string(available)
			if "\r\n\r\n" in headers:
				break
		await process_frame
	var received := headers.begins_with("GET /inventory HTTP/1.") and "\r\n\r\n" in headers
	_check(received, "Received the initial native inventory GET before closing")
	return peer if received else null

func _exercise(host: Node, listener: TCPServer, port: String) -> void:
	OS.set_environment("VAC_P2_EGGS_PORT", str(listener.get_local_port()))
	_press(host.farm_view.inventory_button)
	var peer := await _held_request(listener)
	OS.set_environment("VAC_P2_EGGS_PORT", port)
	if peer == null:
		return
	var old = host.inventory_view
	_check(old != null and old.busy and not old.close_button.disabled and old.snapshot.is_empty(),
		"First GET is pending and the close control is available")
	if old == null:
		return
	var old_id: int = old.get_instance_id()
	var old_ref: WeakRef = weakref(old)
	var request_ref: WeakRef = weakref(old.request)
	await _close_inventory(host)
	if host.inventory_view != null:
		return
	await process_frame
	_check(old_ref.get_ref() == null and request_ref.get_ref() == null, "Closed panel and its native request freed")
	print("Held GET /inventory; closed panel before any response")
	if not await _enter(host, 0):
		return
	await _harvest(host.room_view, 0)
	var rice := int(host.room_view.current.after)
	_check(rice == 2, "Real dispatcher now has two harvested rice")
	if not await _return(host) or not await _open_inventory(host):
		return
	var current = host.inventory_view
	var state: Dictionary = current.snapshot.duplicate(true)
	_check(current.get_instance_id() != old_id and state.get("rice") == rice and current.values.rice.text == str(rice),
		"New panel fetched updated rice from the dispatcher")

	var deadline := Time.get_ticks_msec() + 1200
	peer.poll()
	while peer.get_status() == StreamPeerTCP.STATUS_CONNECTED and Time.get_ticks_msec() < deadline:
		await process_frame
		peer.poll()
	var cancelled := peer.get_status() != StreamPeerTCP.STATUS_CONNECTED
	_check(cancelled, "First native GET disconnected without receiving a response")
	peer.disconnect_from_host()
	await process_frame
	_check(host.inventory_view == current and current.snapshot == state and current.values.rice.text == str(rice)
		and not current.busy and current.status.text.is_empty(), "Cancellation leaves reopened panel intact")
	if cancelled:
		print("Old connection closed without a response; reopened panel retained ", rice, " rice")
