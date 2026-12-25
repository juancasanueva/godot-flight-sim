extends SceneTree
## Tow tractor and scissor lift of the hangar: what moves them, where the driver sits, their surfaces.

const SERVICE := preload("res://flight/director/service.gd")
const DIR := "res://models/hangar/vehicles/"

var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func _initialize() -> void:
	call_deferred("_test")


func _test() -> void:
	var deck := SERVICE.new()
	root.add_child(deck)
	_tractor(deck)
	_lift(deck)
	_surfaces()
	print("Hangar vehicles: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


## Lowest corner of a mesh in the coordinates of the set, whose floor is at 0.
func _lowest(deck: Node3D, part: MeshInstance3D) -> float:
	var place := deck.global_transform.affine_inverse()*part.global_transform
	var low := INF
	for p in part.mesh.get_faces():
		low = minf(low, (place*p).y)
	return low


func _tractor(deck: Node3D) -> void:
	var tug: Node3D = deck.tug
	var body := tug.get_node("Body")
	check(deck.rollers.size() == 4, "Tractor has four wheels")
	for time in [0.0, 3.1, 11.0, 27.4]:
		deck.clock = time
		deck.advance(0)
		for wheel in deck.rollers:
			check(is_equal_approx(wheel.position.y, .317), "Wheels turn about their axle")
			check(absf(_lowest(deck, wheel)) < .003, "%s stands on the floor at %.1f s" % [wheel.name, time])
	# Same clock, same picture.
	var before: Transform3D = body.transform
	deck.advance(5.0)
	deck.clock = 27.4
	deck.advance(0)
	check(body.transform.is_equal_approx(before), "Ride follows the clock alone")
	# Rolling fits the way it drives: the lowest point of a wheel stands still on the floor.
	deck.clock = 1.0
	deck.advance(0)
	var axle: Basis = deck.rollers[0].basis
	var start: float = tug.position.z
	deck.advance(.05)
	var rolled: float = (deck.rollers[0].basis*axle.inverse()).get_euler().x
	check(absf(rolled*.317 - (tug.position.z - start)) < .001, "Wheels roll without slipping")
	# The place of the driver.
	var seat := body.get_node("Seat") as Node3D
	var wheel := body.get_node("SteeringWheel") as MeshInstance3D
	check((seat.basis*Vector3.BACK).is_equal_approx(Vector3.FORWARD), "Driver looks where the tractor drives")
	var at := seat.transform.affine_inverse()*wheel.transform
	check(at.origin.distance_to(Vector3(0, .21, .42)) < .002, "Steering wheel in reach of the driver")
	var normal := at.basis*Vector3.UP
	check(absf(rad_to_deg(normal.angle_to(Vector3.UP)) - 35) < .5 and normal.z < 0, "Steering wheel tilts to the driver")
	check(absf(wheel.get_aabb().size.x*.5 - .19) < .016, "Radius of the steering wheel")
	var up := _clear(body, seat, Vector3(0, .1, 0), Vector3.UP)
	check(up + .1 > .95 and up < 1.2, "Head clear of the roof: %.3f" % (up + .1))
	var floor_ := _clear(body, seat, Vector3(-.03, 0, .50), Vector3.DOWN)
	check(absf(floor_ - .36) < .012, "Cab floor under the feet: %.3f" % floor_)


## How far a ray runs from a place at the seat before it meets the body.
func _clear(body: MeshInstance3D, seat: Node3D, from: Vector3, way: Vector3) -> float:
	var start := seat.transform*from
	var along := seat.basis*way
	var near := INF
	var faces := body.mesh.get_faces()
	for i in range(0, faces.size(), 3):
		var hit = Geometry3D.ray_intersects_triangle(start, along, faces[i], faces[i+1], faces[i+2])
		if hit != null:
			near = minf(near, start.distance_to(hit))
	return near


func _lift(deck: Node3D) -> void:
	var base: Node3D = deck.platform.get_parent()
	for wheel in base.find_children("Drive*", "MeshInstance3D", false):
		check(absf(_lowest(deck, wheel)) < .003, "%s stands on the floor" % wheel.name)
	var heights := []
	for step in 9:
		deck.clock = (step/8.0 - .5)*PI/.32
		deck.advance(0)
		heights.append(deck.platform.position.y)
		for i in 2:
			var pin := Vector3.BACK*(.86 if i == 0 else -.86)
			var low: Transform3D = deck.lower[i].transform
			var high: Transform3D = deck.upper[1-i].transform
			check((low*pin).is_equal_approx(high*pin), "Links meet at the hinge")
			check(absf((low*-pin).y - .514) < .001, "Links stay in the track of the base")
			check(absf((high*-pin).y - deck.platform.position.y + .086) < .001, "Links stay in the track of the basket")
		# The rod stays in its barrel, 1.14 long, and never reaches its foot.
		var barrel: Node3D = base.get_node("Barrel")
		var piston: Node3D = base.get_node("Piston")
		var stretch := barrel.position.distance_to(piston.position)
		check(stretch - .95 > .05 and stretch - .95 < 1.10, "Rod in its barrel: %.3f" % stretch)
		check((barrel.basis*Vector3.FORWARD).is_equal_approx(piston.basis*Vector3.BACK), "Rod and barrel in line")
		check((deck.lower[0].transform*deck.LOWER_EYE).is_equal_approx(barrel.position)
			and (deck.upper[0].transform*deck.UPPER_EYE).is_equal_approx(piston.position), "Cylinder hangs on its eyes")
	check(absf(heights[0] - 1.0) < .001 and absf(heights[8] - 2.66) < .001, "Travel of the basket")


func _surfaces() -> void:
	for model in ["tractor", "lift"]:
		var scene: Node = load(DIR + model + ".glb").instantiate()
		var triangles := 0
		for part: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
			for i in part.mesh.get_surface_count():
				var paint := part.mesh.surface_get_material(i) as BaseMaterial3D
				check(paint != null and paint.resource_path.ends_with(".tres"), "%s: %s has its surface" % [model, part.name])
				triangles += part.mesh.surface_get_array_index_len(i)/3
		scene.free()
		check(triangles < (60000 if model == "tractor" else 40000), "%s: %d triangles" % [model, triangles])
	var sheets := ["tractor", "tractor_normal", "tractor_orm", "tractor_glass", "lift", "lift_normal", "lift_orm",
		"boarding", "boarding_normal", "boarding_orm"]
	for sheet in sheets:
		if not ResourceLoader.exists(DIR + sheet + ".webp"):
			check(false, "Missing " + sheet)
			continue
		var picture := load(DIR + sheet + ".webp") as Texture2D
		var image := picture.get_image()
		check(image.has_mipmaps() and image.is_compressed() and maxi(image.get_width(), image.get_height()) <= 2048,
			sheet + ": compressed with smaller levels")
