extends Node

class WebRequest extends Node:
	signal request_completed(result: int, status: int, headers: PackedStringArray, body: PackedByteArray)

	var timeout := 4.0

	func request(url: String, _headers: PackedStringArray = [], method: int = HTTPClient.METHOD_GET, body := "") -> Error:
		var path_start := url.find("/", url.find("://") + 3)
		var browser := JavaScriptBridge.get_interface("window")
		if path_start < 0 or browser == null or browser.vacP2Request == null:
			return ERR_UNAVAILABLE
		var raw: Variant = browser.vacP2Request("POST" if method == HTTPClient.METHOD_POST else "GET", url.substr(path_start), body)
		var packet: Variant = JSON.parse_string(raw) if raw is String else null
		if not packet is Dictionary or not packet.has("status") or not packet.has("payload"):
			return ERR_INVALID_DATA
		request_completed.emit.call_deferred(HTTPRequest.RESULT_SUCCESS, int(packet.status), PackedStringArray(), JSON.stringify(packet.payload).to_utf8_buffer())
		return OK

func create_request() -> Node:
	return WebRequest.new()
