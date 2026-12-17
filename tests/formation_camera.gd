extends "res://tests/lighting.gd"

class Terrain extends Node3D:
	var elevation := 0.0
	func height_at(_x: float, _z: float) -> float:
		return elevation

var bay := Terrain.new()
var camera := Camera3D.new()
var jets: Array[Node3D] = [Node3D.new(), Node3D.new()]

func test() -> void:
	root.add_child(screen)
	for node in [bay,camera,jets[0],jets[1]]:
		screen.add_child(node)
	var script := load("res://flight/director/formation_camera.gd")
	if not script or not script.can_instantiate():
		quit(1)
		return
	var rig = script.new()
	check(rig.SHOTS.size() == 4, "four named formation angles")
	for size in [Vector2i(1600,900), Vector2i(800,1000), Vector2i(2100,900)]:
		screen.size = size
		for slot in [Vector3(19,0,14), Vector3(22,0,0), Vector3(33,0,25)]:
			var leader := Transform3D(Basis.IDENTITY, Vector3(7800,700,22100))
			jets[0].position = leader.origin + slot
			jets[1].position = leader.origin + slot * Vector3(-1,1,1)
			var directions: Array[Vector3] = []
			for shot_index in rig.SHOTS.size():
				rig.frame(camera,leader,jets,bay,shot_index,0)
				check_framing(leader)
				check_separation(leader)
				var start := camera.transform
				for previous in directions:
					check(start.basis.z.angle_to(previous) > 0.5, "distinct shot direction")
				directions.append(start.basis.z)
				rig.frame(camera,leader,jets,bay,shot_index,4)
				check_framing(leader)
				check_separation(leader)
				var arc := start.basis.z.angle_to(camera.basis.z)
				check(arc > 0.025 and arc < 0.6, "gentle tracking arc")
				rig.frame(camera,leader,jets,bay,shot_index,0)
				check(camera.transform.is_equal_approx(start), "same cut is repeatable")

	# A climbing turn with the inside aircraft still catching up.
	bay.elevation = 238.0
	var climb := Transform3D(Basis.from_euler(Vector3(0.75,1.1,1.2)),Vector3(-150,260,630))
	jets[0].transform = climb.translated_local(Vector3(25,0,14))
	jets[1].transform = Transform3D(Basis.IDENTITY,climb.origin+Vector3(-18,-12,56))
	var trailing := jets[1].transform
	for shot_index in rig.SHOTS.size():
		rig.frame(camera,climb,jets,bay,shot_index,7)
		bay.elevation = camera.position.y + 8
		rig.frame(camera,climb,jets,bay,shot_index,7)
		check(camera.position.y >= bay.elevation + 2, "camera clears local terrain")
		check_framing(climb)
		bay.elevation = 238.0
	check(jets[1].transform == trailing, "director leaves flight state untouched")
	print("Formation camera: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)

func check_separation(leader: Transform3D) -> void:
	var centers := [camera.unproject_position(leader.origin)]
	for jet in jets:
		var point := camera.unproject_position(jet.position)
		for other in centers:
			check(point.distance_to(other) > 0.12*mini(screen.size.x,screen.size.y), "distinct silhouettes")
		centers.append(point)

func check_framing(leader: Transform3D) -> void:
	var bounds := Rect2(camera.unproject_position(leader.origin), Vector2.ZERO)
	for pose: Transform3D in [leader,jets[0].transform,jets[1].transform]:
		for x in [-10,10]:
			for y in [-4,4]:
				for z in [-11,11]:
					var point := pose * Vector3(x,y,z)
					check(camera.to_local(point).z < -camera.near, "jet clears near plane")
					bounds = bounds.expand(camera.unproject_position(point))
	var viewport := Vector2(screen.size)
	var safe := Rect2(viewport * 0.03, viewport * 0.94)
	check(safe.encloses(bounds), "full airframes in shot: %s vs %s" % [bounds,safe])
	var fill := bounds.size / viewport
	check(maxf(fill.x,fill.y) > 0.65, "flight fills the frame")
