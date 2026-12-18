extends RefCounted
## Track the flight, not just the lead jet. Camera movement is relative
## to the cut so a paused or restarted shot has a repeatable pose.
const SHOTS := ["High chase", "Head-on", "Wing sweep", "Overhead"]
const FILL := 0.86
const AIRFRAME := AABB(Vector3(-10,-4,-11), Vector3(20,8,22))

# Standalone shots have no flight history to carry the horizon through a loop.
func _shot_basis(leader: Basis) -> Basis:
	var attitude := leader.get_euler()
	attitude.z *= .35
	return Basis.from_euler(attitude)

func frame(camera: Camera3D, leader: Transform3D, jets: Array[Node3D], bay: Node3D,
		shot: int, age: float, reference := _shot_basis(leader.basis)) -> void:
	var sweep := sin(age*0.16)
	var rise := sin(age*0.21)
	var azimuth := 0.47 - 0.14*sweep
	var elevation := 0.58 + 0.08*rise
	match shot:
		1:
			azimuth = PI + 0.14 - 0.39*sweep
			elevation = 0.19 + 0.09*rise
		2:
			azimuth = -1.18 + 0.13*sweep
			elevation = 0.68 - 0.10*rise
		3:
			azimuth = -0.22 + 0.28*sweep
			elevation = 1.28 + 0.11*rise

	var arm := reference * Basis(Vector3.UP,azimuth) * Basis(Vector3.RIGHT,-elevation)
	var size := camera.get_viewport().get_visible_rect().size
	var aspect := size.x / size.y
	var slope := tan(deg_to_rad(17.0)) / minf(aspect,1.0)
	var aperture := Vector2(aspect,1.0) * slope * FILL
	var points := PackedVector3Array()
	_append_corners(points,leader)
	for jet in jets:
		_append_corners(points,jet.global_transform)

	# In camera axes each corner must satisfy |x - center| <= (distance - z)
	# times the horizontal aperture, and likewise for y. Fit both edges
	# separately so the closest wing doesn't force the whole shot off center.
	var low := Vector2.INF
	var high := -Vector2.INF
	for point in points:
		var local := (point - leader.origin) * arm
		var xy := Vector2(local.x,local.y)
		low = low.min(xy - aperture*local.z)
		high = high.max(xy + aperture*local.z)
	var center := (low + high)*0.5
	var distances := (high - low)*0.5 / aperture
	var target := leader.origin + arm.x*center.x + arm.y*center.y
	var eye := target + arm.z*maxf(distances.x,distances.y)
	var floor_y: float = bay.height_at(eye.x,eye.z) + 3.0
	if eye.y < floor_y:
		eye.y = floor_y
		# Preserve the roll when the terrain pushes the rig uphill. Refit
		# the lens because the closest aircraft may now be a different one.
		arm = Basis(Quaternion(arm.z,(eye-target).normalized())) * arm
		slope = 0.0
		for point in points:
			var local := (point-eye) * arm
			slope = maxf(slope,maxf(absf(local.x)/aspect,absf(local.y)) / (-local.z*FILL))
	camera.near = 0.25
	camera.fov = rad_to_deg(2.0*atan(slope))
	camera.global_transform = Transform3D(arm,eye)

func _append_corners(points: PackedVector3Array, pose: Transform3D) -> void:
	for i in 8:
		points.append(pose * AIRFRAME.get_endpoint(i))
