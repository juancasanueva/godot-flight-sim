extends "res://scenery/harbor/models.gd"
## Regional aircraft and lightweight fallbacks. Tires at y=0, nose towards -Z.

const Fleet := preload("res://flight/airframe/aircraft.gd")
const Leg := preload("res://flight/airframe/rig.gd")
const GROUND_OFFSET := Vector3.UP * 2.0

const GREY := Color(0.36, 0.41, 0.47)
const SHEET_METAL := Color(0.59, 0.62, 0.65)
const NAVY := Color(0.025, 0.09, 0.19)
const CANOPY := Color(0.032, 0.09, 0.13)


static func fighter(variant: String) -> Node3D:
	if not ResourceLoader.exists(Fleet.PATHS[variant]):
		return null
	var model := Fleet.create(variant)
	if model.has_node(variant + "Body"):
		return model
	# The player factory can substitute a Falcon for an invalid rig.
	model.free()
	return null


class Eagle extends Node3D:
	var legs: Array[Leg] = []

	func setup(model: Node3D) -> void:
		add_child(model)
		model.position = GROUND_OFFSET
		for part: MeshInstance3D in model.get_children():
			part.visibility_range_end = 6000
		var trim := Node3D.new()
		model.add_child(trim)
		for label in Fleet.LEGS:
			var leg := Leg.new()
			trim.add_child(leg)
			leg.attach(model, trim, label)
			legs.append(leg)

	func update_gear() -> void:
		# Use height, not elapsed time: replay and clock jumps can seek mid-leg.
		var extension := 1.0 - smoothstep(25.0, 100.0, position.y)
		for leg in legs:
			leg.deploy(extension)


func aircraft(naval: bool) -> ArrayMesh:
	if naval:
		_body(2.1, [Vector2(-9, 0.04), Vector2(-5.4, 0.79), Vector2(-2, 1.0),
			Vector2(2, 1.2), Vector2(6.6, 0.76)], GREY)
		_body(2.75, [Vector2(-5.7, 0.1), Vector2(-4, 0.72), Vector2(-2.6, 0.65),
			Vector2(-1, 0.05)], CANOPY)
		box(0, 2.2, 0.2, 12.5, 0.22, 5.2, GREY, 0.24)
		box(0, 2, 6.1, 8.2, 0.17, 3.2, GREY, 0.23)
		for side in [-1, 1]:
			box(side * 1.14, 1.95, 1.9, 1.38, 1.25, 9.5, GREY, 0.8, 0.84)
			box(side * 1.14, 1.99, -2.91, 0.96, 0.92, 0.36, STEEL)
			box(side * 1.14, 1.9, 6.92, 1.1, 1.08, 0.86, STEEL)
			_fin(side * 1.25, 2.45, 4.3, 3, NAVY, side * 0.75)
			box(side * 6.16, 2.2, 2.35, 0.2, 0.25, 2.6, STEEL)
	else:
		_body(1.46, [Vector2(-3.7, 0.17), Vector2(-3.1, 0.51), Vector2(-1, 0.7),
			Vector2(0.75, 0.61), Vector2(4, 0.19)], WHITE)
		box(0, 1.97, -0.5, 1.36, 0.88, 2.45, CANOPY, 0.91, 0.76)
		box(0, 2.43, -0.7, 11.6, 0.18, 1.72, WHITE, 0.95)
		box(0, 1.5, 3.56, 4.1, 0.12, 1.14, WHITE, 0.65)
		_fin(0, 1.53, 3, 1.38, RED, 0)
		box(0, 1.45, -3.76, 0.12, 2.16, 0.09, STEEL)
		for side in [-1, 1]:
			box(side * 5.55, 2.43, -0.7, 0.42, 0.19, 1.73, RED)
			box(side * 0.68, 1.5, -0.8, 0.04, 0.17, 3.4, RED)
	var gear := 1.65 if naval else 0.96
	for side in [-1, 0, 1]:
		var x: float = side * gear
		var z := 0.65 if side else -gear * 2.5
		box(x, gear / 2 + 0.28, z, 0.12, gear, 0.12, SHEET_METAL)
		box(x, 0.24, z, 0.24, 0.48, 0.46, STEEL)
	return finish()


func _fin(x: float, y: float, z: float, height: float, paint: Color, cant: float) -> void:
	box(x, y + height / 2, z, 0.19, height, height * 1.17, paint, 1, 0.46)
	for i in range(vertices.size() - 4, vertices.size()):
		vertices[i] += Vector3(cant, 0, height * 0.57)


func _body(y: float, profile: Array[Vector2], paint: Color) -> void:
	for i in profile.size():
		var ring := vertices.size()
		for j in 12:
			var a := TAU * j / 12
			var r := profile[i].y
			vertices.append(Vector3(r * cos(a), y + r * sin(a), profile[i].x))
			colors.append(paint)
			if i:
				var p := ring + j
				var q := ring + (j + 1) % 12
				indices.append_array(PackedInt32Array([p - 12, p, q, p - 12, q, q - 12]))
