extends Node3D
## Formation membership outlives a camera cut. Replay borrows the same
## exterior meshes, but never advances the pilots' steering state.

var wingmen := preload("res://flight/wingmen.gd").new()
var rig := preload("res://flight/director/formation_camera.gd").new()
var shot := -1
var age := 0.0


func _ready() -> void:
	add_child(wingmen)


func leave_shot(game: Node) -> void:
	if shot < 0:
		return
	shot = -1
	game.cinema.tracking = false
	# Chase smoothing has been idle during tracking. Resume looking forward.
	game.camera_yaw = game.plane.yaw
	game.camera_pitch = game.plane.pitch
	game.camera_bank = game.plane.roll * .27


func clear(game: Node) -> void:
	leave_shot(game)
	wingmen.dismiss()
	wingmen.show()


func _airborne(game: Node) -> bool:
	return not game.runway.rolling and game.clearance >= 30.0


func command(game: Node, key: Key, shift: bool) -> void:
	if not _airborne(game):
		game.cinema.notice("Climb to 30 m above terrain for formation flight")
		return
	if wingmen.jets.is_empty():
		wingmen.join(game)
		game.cinema.notice("Wingmen joining    /    Shift + ,   Change formation")
	elif key == KEY_COMMA:
		if shift:
			wingmen.pattern = (wingmen.pattern + 1) % wingmen.PATTERNS.size()
			game.cinema.notice("Formation    /    " + wingmen.PATTERNS[wingmen.pattern])
		else:
			clear(game)
			game.cinema.notice("Wingmen dismissed")
		return
	if shot == rig.SHOTS.size() - 1:
		leave_shot(game)
		return
	shot += 1
	age = 0.0
	game.cinema.station = 0
	game.cinema.tracking = true


func advance(game: Node, dt: float) -> void:
	if wingmen.jets.is_empty():
		return
	if not _airborne(game):
		clear(game)
		game.cinema.notice("Low altitude    /    Wingmen breaking away")
		return
	wingmen.advance(game, dt)


func frame(game: Node, dt: float) -> void:
	age += dt
	rig.frame(game.camera, game.jet.transform, wingmen.jets, game.bay, shot, age)
	game.cinema.focus_lens(game.camera, game.camera.position.distance_to(game.jet.position))


func title() -> String:
	return "%s   /   %s     •     Period   Next view     Comma   Dismiss" % [
		wingmen.PATTERNS[wingmen.pattern].to_upper(), rig.SHOTS[shot]]


func restore(game: Node, poses: Array[Transform3D], resume: bool) -> void:
	if poses.is_empty():
		if resume:
			clear(game)
		else:
			wingmen.hide()
		return
	if wingmen.jets.is_empty():
		wingmen.join(game)
	wingmen.show()
	for i in poses.size():
		wingmen.jets[i].transform = poses[i]
