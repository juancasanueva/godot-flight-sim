extends Node3D
## Visual speed brakes in airframe coordinates (+Z aft). Lower mounts face down.

class Mount extends Node3D:
	var panel := MeshInstance3D.new()
	var ram := MeshInstance3D.new()
	var sleeve := MeshInstance3D.new()
	var travel: float
	var pin: Vector3
	var socket: Vector3

	func open(amount: float) -> void:
		# Follow the taper of the closed skin, then lift away from it.
		panel.rotation.x = deg_to_rad(5.0 - travel * amount)
		var stroke := panel.basis * pin - socket
		ram.position = socket + stroke * 0.5
		ram.rotation.x = atan2(stroke.z, stroke.y)
		ram.scale.y = stroke.length()
		sleeve.rotation.x = ram.rotation.x
		sleeve.position = socket + sleeve.basis.y * sleeve.get_aabb().end.y


func setup(airframe: String, local_body: bool) -> void:
	match airframe:
		"Barak":
			for side in [-1, 1]:
				_door(Vector3(side * .88, -.015, 5.35), .33, .9, 60)
				_door(Vector3(side * .88, -.185, 5.35), .33, .9, -60)
		"Falcon":
			for side in [-1, 1]:
				if local_body:
					_door(Vector3(side * 0.85, -0.02, 5.26), 0.33, 0.9, 60)
					_door(Vector3(side * 0.85, -0.19, 5.26), 0.33, 0.9, -60)
				else:
					_door(Vector3(side * 1.02, 0.02, 5.36), 0.36, 0.69, 60)
					_door(Vector3(side * 1.02, -0.13, 5.36), 0.36, 0.69, -60)
		"Eagle", "Strike":
			var crown := 1.25 if airframe == "Strike" else 0.93
			_door(Vector3(0, crown, -0.45), 1.18, 2.85, 55)
		"Fulcrum":
			_door(Vector3(0, .03, 5.26), .69, 1.33, 55)
			_door(Vector3(0, -.30, 5.26), .61, 1.19, -45)
		"Flagon":
			for side in [-1, 1]:
				_door(Vector3(side * .69, .14, 5.30), .39, .82, 50)
				_door(Vector3(side * .69, -.94, 5.30), .39, .82, -50)
		"Mirage":
			for side in [-1, 1]:
				_door(Vector3(side * 1.65, -.14, 2.26), .78, .51, 57, -side * .045)
				_door(Vector3(side * 1.65, -.34, 2.26), .78, .51, -57, side * .025)
		"Gripen":
			for side in [-1, 1]:
				_door(Vector3(side * .73, -.01, 5.07), .31, .82, 58, -side * .35)
				_door(Vector3(side * .71, -.31, 5.07), .31, .82, -58, side * .45)
		"Warthog":
			# Split doors follow the dihedral of the outboard ailerons.
			for side in [-1, 1]:
				_door(Vector3(side * 6.52, .78, .64), 2.88, 1.02, 52, side * .10)
				_door(Vector3(side * 6.52, .63, .64), 2.88, 1.02, -52, side * .10)
		"Tomcat":
			_door(Vector3(0, 0.32, 7.0), 1.38, 1.69, 65)
			for side in [-1, 1]:
				_door(Vector3(side * 0.41, -0.02, 6.85), 0.62, 1.7, -52)
	pose(0.0)


func pose(amount: float) -> void:
	visible = amount > 0.0 and get_child_count() > 0
	var extension := clampf(amount, 0.0, 1.0)
	for mount: Mount in get_children():
		mount.open(extension)


func _door(pivot: Vector3, width: float, chord: float, degrees: float, cant := 0.0) -> void:
	var mount := Mount.new()
	add_child(mount)
	mount.position = pivot
	mount.rotation.z = cant + (PI if degrees < 0 else 0.0)
	mount.travel = absf(degrees)
	mount.pin = Vector3.BACK * (chord * 0.52)
	mount.socket = Vector3(0, -0.12, 0.74) * chord
	mount.panel.name = "Panel"
	mount.panel.mesh = _plate(width, chord)
	mount.add_child(mount.panel)
	var radius := 0.014 + 0.012 * chord
	var hinge := MeshInstance3D.new()
	hinge.mesh = _cylinder(radius * 1.4, width * 0.63, Color("475261"))
	hinge.rotation.z = PI / 2
	mount.add_child(hinge)
	mount.ram.name = "Ram"
	mount.ram.mesh = _cylinder(radius, 1.0, Color("c9d4db"))
	mount.add_child(mount.ram)
	mount.sleeve.mesh = _cylinder(radius * 1.65, chord * 0.23, Color("39414b"))
	mount.add_child(mount.sleeve)


func _cylinder(radius: float, height: float, color: Color) -> CylinderMesh:
	var metal := StandardMaterial3D.new()
	metal.albedo_color = color
	metal.metallic = 0.68
	metal.roughness = 0.32
	var cylinder := CylinderMesh.new()
	cylinder.radial_segments = 10
	cylinder.rings = 0
	cylinder.top_radius = radius
	cylinder.bottom_radius = radius
	cylinder.height = height
	cylinder.material = metal
	return cylinder


func _plate(width: float, chord: float) -> ArrayMesh:
	# Bevel the rim and step down into the recessed face. The red oxide
	# underside only comes into view as the door swings open.
	var outline := [
		Vector3(-0.25, 0, 0), Vector3(0.25, 0, 0), Vector3(0.5, 0, 0.26),
		Vector3(0.46, 0, 0.9), Vector3(0.34, 0, 1), Vector3(-0.34, 0, 1),
		Vector3(-0.46, 0, 0.9), Vector3(-0.5, 0, 0.26)
	]
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_smooth_group(-1)
	var center := Vector3.BACK * 0.5 * chord
	var rim := PackedVector3Array()
	for point in outline:
		rim.append(point * Vector3(width, 1, chord))
	var depth := 0.012 + chord * 0.008
	# Each pair gives radius fraction and height in units of panel depth.
	var rings := [Vector2(0, -0.6), Vector2(0.82, -0.6), Vector2(0.86, -1),
		Vector2(1, -1), Vector2(1, 0.6),
		Vector2(0.96, 1), Vector2(0.89, 1), Vector2(0.87, 0.74), Vector2(0, 0.74)]
	var colors := ["803f37", "532d2a", "984b40", "36414d", "b3bdc6", "737f8c", "394351", "8b98a5"]
	for layer in colors.size():
		tool.set_color(Color(colors[layer]).srgb_to_linear())
		var a: Vector2 = rings[layer]
		var b: Vector2 = rings[layer + 1]
		var start := center + Vector3.UP * a.y * depth
		var end := center + Vector3.UP * b.y * depth
		for i in rim.size():
			var p := rim[i - 1] - center
			var q := rim[i] - center
			if a.x > 0:
				tool.add_vertex(start + p * a.x)
				tool.add_vertex(start + q * a.x)
				tool.add_vertex(end + p * b.x)
			if b.x > 0:
				tool.add_vertex(end + p * b.x)
				tool.add_vertex(start + q * a.x)
				tool.add_vertex(end + q * b.x)
	var paint := StandardMaterial3D.new()
	paint.vertex_color_use_as_albedo = true
	paint.metallic = 0.32
	paint.roughness = 0.45
	tool.set_material(paint)
	tool.generate_normals()
	return tool.commit()
