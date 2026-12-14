extends RefCounted
## Shared low-poly geometry. One surface per plant, no per-leaf nodes.
var meshes := {}

func plant(species: String) -> MeshInstance3D:
	if not meshes.has(species):
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		if species == "CROP_04":
			_onion(st)
		else:
			_spinach(st)
		st.generate_normals()
		var paint := StandardMaterial3D.new()
		paint.vertex_color_use_as_albedo = true
		paint.cull_mode = BaseMaterial3D.CULL_DISABLED
		st.set_material(paint)
		meshes[species] = st.commit()
	var sprout := MeshInstance3D.new()
	sprout.mesh = meshes[species]
	return sprout

func _face(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, color: Color) -> void:
	st.set_color(color)
	for point in [a,b,c]:
		st.add_vertex(point)

func _stem(st: SurfaceTool, a: Vector3, b: Vector3, lower: float, upper: float, color: Color) -> void:
	for k in 6:
		var u := Vector3.RIGHT.rotated(Vector3.UP, k * TAU / 6)
		var v := Vector3.RIGHT.rotated(Vector3.UP, (k+1) * TAU / 6)
		_face(st, a+u*lower, a+v*lower, b+u*upper, color)
		_face(st, b+u*upper, a+v*lower, b+v*upper, color)

func _onion(st: SurfaceTool) -> void:
	for k in 7:
		var axis := Vector3.RIGHT.rotated(Vector3.UP, k * 2.40)
		var spread := 0.025 * k
		var base := axis * spread * 0.5
		var neck := base + Vector3.UP * 0.14
		var bend := neck + axis * spread * 0.45 + Vector3.UP * (0.33 - spread)
		var tip := bend + axis * spread * 0.6 + Vector3.UP * 0.16
		_stem(st, base, neck, 0.043, 0.032, Color("#f3efa5"))
		_stem(st, neck, bend, 0.032, 0.027, Color("#419652") if k%2 else Color("#6abd50"))
		_stem(st, bend, tip, 0.027, 0.001, Color("#99d959"))

func _spinach(st: SurfaceTool) -> void:
	for k in 8:
		var axis := Vector3.RIGHT.rotated(Vector3.UP, k * 2.40)
		var side := Vector3.UP.cross(axis) * 0.095
		var joint := axis * 0.08 + Vector3.UP * (0.32 - 0.026*k)
		_stem(st, Vector3.ZERO, joint, 0.017, 0.012, Color("#8bc548"))
		var ridge := joint + axis * 0.10 + Vector3.UP * 0.11
		var tip := joint + axis * 0.27 + Vector3.UP * 0.08
		for signum: int in [-1,1]:
			var edge := joint + axis * 0.08 + side * signum + Vector3.UP * 0.058
			var lobe := joint - axis * 0.038 + side * signum * 0.69
			var green := Color("#329645") if signum == 1 else Color("#60bf39")
			_face(st, joint, lobe, edge, green)
			_face(st, joint, edge, ridge, green)
			_face(st, ridge, edge, tip, green)
			_face(st, ridge + Vector3.UP * 0.003, ridge + side * signum * 0.09, tip, Color("#b9e55a"))
