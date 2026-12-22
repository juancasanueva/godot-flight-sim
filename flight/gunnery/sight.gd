extends Control
## Project a continuous stream of virtual, dispersion-free rounds from past poses.
const Rounds := preload("res://flight/gunnery/rounds.gd")
const PIPPER_AGE := .5
const STEP := .05
const HALF_PATH := 7
const HISTORY := PIPPER_AGE + STEP * HALF_PATH
var samples: Array[Rounds.Round] = []
var initial_speed: Vector3
var path := PackedVector2Array()
var bore: Vector2
var aim: Vector2
var ammo := 0
var available := true
var missile_label := ""
var tally := ""
var hit := false
var color := Color("50ff70")
var targets := preload("res://flight/gunnery/target_lock.gd").new()
const SHADOW := Color(.018,.056,.075,.82)
const GOLD := Color("ffd188")

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

func reset() -> void:
	samples.clear()
	path.clear()
	targets.clear()

func record(gun: Rounds, dt: float, pose: Transform3D, speed: Vector3) -> void:
	# Match a shot emitted at the beginning of this physics step. Keep sampling
	# even with the trigger released, HUD hidden or render frame rate changing.
	if samples.is_empty():
		initial_speed = speed
	var shot: Rounds.Round
	while samples.size() > 1 and samples[1].time <= gun.elapsed - HISTORY:
		shot = samples.pop_front()
	if not shot:
		shot = Rounds.Round.new()
	shot.time = gun.elapsed
	shot.stop = shot.time + Rounds.LIFE
	shot.origin = pose * gun.muzzle - speed * dt
	shot.velocity = speed - pose.basis.z * Rounds.MUZZLE_SPEED
	samples.append(shot)

func _project(camera: Camera3D, now: float) -> void:
	path.clear()
	aim = bore
	if samples.is_empty():
		return
	var index := samples.size() - 1
	for i in range(-HALF_PATH, HALF_PATH + 1):
		var age := PIPPER_AGE + i * STEP
		var fired := now - age
		while index > 0 and samples[index].time > fired:
			index -= 1
		var shot := samples[index]
		var point := shot.point(now)
		if fired < shot.time:
			# Fill the first fraction of a sortie with straight flight.
			point = shot.point(shot.time + age) - initial_speed * (shot.time - fired)
		elif index + 1 < samples.size():
			var next := samples[index + 1]
			point = point.lerp(next.point(now), inverse_lerp(shot.time, next.time, fired))
		if camera.is_position_behind(point):
			if i == 0:
				aim = Vector2(-100,-100)
			continue
		var projected := camera.unproject_position(point)
		if i == 0:
			aim = projected
		path.append(projected)
	if path.size() != 2 * HALF_PATH + 1:
		path.clear()

func update_sight(game: Node, cannon: Node) -> void:
	var gun = cannon.rounds
	ammo = gun.ammo
	missile_label = cannon.missile.label if cannon.missile else ""
	available = not missile_label.is_empty() or cannon.fitted()
	tally = ""
	if cannon.training.visible and game.missions.id not in [game.missions.Board.WAR, game.missions.Board.DUEL]:
		tally = "RANGE   %02d / %02d" % [cannon.training.score(gun.elapsed), cannon.training.total()]
	hit = not gun.hits.is_empty() and not gun.hits.back().has("enemy") and gun.elapsed - gun.hits.back().time < .16
	var camera: Camera3D = game.camera
	if available and (cannon.training.visible or cannon.missile_range > 0):
		targets.update(cannon.training, camera, game.jet.global_position, gun.elapsed, size, _scale_ui(),
			cannon.missile, game.jet.visible, game.panel.view_depression(game.effects.trim.airframe))
		if targets.shoot and cannon.stock.get(cannon.mode, 1) <= 0:
			targets.shoot = false
		if targets.shoot and cannon.missiles.pending(cannon.training.targets[targets.locked]):
			targets.shoot = false
	else:
		targets.clear()
	if not missile_label.is_empty():
		queue_redraw()
		return
	var point: Vector3 = game.jet.transform * (gun.muzzle + Vector3.FORWARD * 900)
	bore = Vector2(-100,-100) if camera.is_position_behind(point) else camera.unproject_position(point)
	_project(camera, gun.elapsed)
	queue_redraw()

func _scale_ui() -> float:
	return clampf(size.y / 900, .85, 1.65)

func _draw() -> void:
	var scale_ui := _scale_ui()
	targets.draw(self, color, scale_ui)
	draw_set_transform(Vector2(32,32)*scale_ui, 0, Vector2.ONE*scale_ui)
	var label := "GUN    %04d" % ammo if available else "NO PODS"
	if not missile_label.is_empty():
		label = missile_label
	var ink := color if not missile_label.is_empty() or (available and ammo) else GOLD
	var font := ThemeDB.fallback_font
	draw_rect(Rect2(0,0,131,34 if not tally else 62),SHADOW)
	draw_rect(Rect2(0,0,3,34 if not tally else 62),ink)
	draw_string(font, Vector2(15,23), label, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, ink)
	if tally:
		draw_string(font, Vector2(15,50), tally, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, GOLD)
	if not available or not missile_label.is_empty():
		return
	var crosshair := (bore - aim) / scale_ui
	var left := PackedVector2Array()
	var right := PackedVector2Array()
	# Let the funnel collapse into the ring when flying straight, rather
	# than drawing several overlapping strokes across the centre dot.
	var strength := smoothstep(25.0, 46.0, crosshair.length())
	if not path.is_empty() and strength > 0:
		strength *= smoothstep(20.0, 40.0, path[0].distance_to(path[-1]) / scale_ui)
		var side := path[0].direction_to(path[-1]).orthogonal()
		for i in path.size():
			var center := (path[i] - aim) / scale_ui
			var offset := side * (13 + 22 * pow(1.0 - float(i)/(path.size()-1), 2))
			left.append(center - offset)
			right.append(center + offset)
	draw_set_transform(aim, 0, Vector2.ONE * scale_ui)
	for outline in [true,false]:
		var pen := SHADOW if outline else color
		var width := 3.2 if outline else 1.55
		if strength > 0:
			var guide := Color(pen, pen.a * strength)
			if not left.is_empty():
				draw_polyline(left, guide, width, true)
				draw_polyline(right, guide, width, true)
			draw_line(crosshair - Vector2(9,0), crosshair + Vector2(9,0), guide, width, true)
			draw_line(crosshair - Vector2(0,7), crosshair + Vector2(0,7), guide, width, true)
		draw_arc(Vector2.ZERO, 12, 0, TAU, 56, pen, width, true)
		draw_line(Vector2(0,-18), Vector2(0,-12), pen, width, true)
		draw_circle(Vector2.ZERO, width + .5, pen, true, -1, true)
		if hit:
			for i in 4:
				var diag := Vector2.from_angle(PI/4 + PI*.5*i)
				draw_line(diag*17, diag*24, SHADOW if outline else GOLD, width, true)
