extends Control
## One-colour HUD for flight with a weapon selected: radar, stores, damage and threats.
## refresh() gathers what the pilot must know; _draw() only lays it out.
const Stroke := preload("res://flight/gunnery/stroke.gd")
const Rounds := preload("res://flight/gunnery/rounds.gd")
const Field := preload("res://flight/gunnery/range.gd")
const GREEN := Color("50ff70")
const RED := Color("ff4a35")
const AMBER := Color("ffc04a")
const ALLY := Color("5cc8ff")
const PALE := Color("e9fff0")
const RADAR := 8000.0 # Metres from the jet to the top of the scope.
const OWN := .3 # The jet sits this far below the middle, to see more ahead.
const NEWS := 1.2 # Seconds a hit message stays.
# Half of a jet seen from above, nose up, in units of its length.
const JET := [Vector2(0, -.5), Vector2(.035, -.36), Vector2(.05, -.14), Vector2(.3, .14), Vector2(.3, .2),
	Vector2(.06, .2), Vector2(.065, .3), Vector2(.17, .4), Vector2(.17, .45), Vector2(.045, .46)]

var ink := GREEN
var alert := "" # What an enemy is doing to us.
var caution := "" # What our own jet needs.
var message := ""
var time := ""
var tally := ""
var extra := ""
var target := ""
var rows: Array[Array] = [] # Label, amount, selected.
var blips: Array[Dictionary] = []
var incoming: Array[float] = [] # Bearing of each missile, 0 ahead, clockwise.
var damage := 0.0
var throttle := 0.0
var instruments := false # Speed and altitude; the cockpit has its own.

var _speed := 0
var _height := 0
var _loads := "" # Mach number and load, in the realistic model.
var _course := 0.0
var _path := Vector2(-100, -100)
var _centre: Vector2
var _shoot := false
var _blink := 0.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hide()


func _clock(seconds: float) -> String:
	seconds = maxf(0, seconds)
	return "%02d:%02d.%02d" % [int(seconds / 60), int(seconds) % 60, int(seconds * 100) % 100]


func refresh(game: Node, cannon: Node) -> void:
	var gun: Rounds = cannon.rounds
	var now := gun.elapsed
	var missions = game.missions
	var duel = missions.fight
	var plane = game.plane
	_blink = game.clock
	instruments = not (game.instruments and not game.profile_view)
	_speed = roundi(plane.indicated * 1.94384)
	_loads = "M %.2f    G %.1f" % [plane.aero.mach, plane.aero.load] if plane.aero else ""
	_height = roundi(plane.position.y * 3.28084)
	_course = plane.yaw
	throttle = plane.throttle
	_threats(duel, now)
	_stores(cannon, duel)
	_scope(game, cannon, duel, now)
	_news(cannon, now)
	var board = missions.board
	var war: bool = missions.id == missions.Board.WAR
	if war:
		time = missions.campaign.time()
		tally = "%s   %s" % [duel.mine.title.to_upper(), duel.task().to_upper()]
		extra = duel.guide.text
	elif missions.id == missions.Board.DUEL:
		var kills: int = missions.progress()
		time = _clock(now)
		tally = "WAVE %d   KILLS %d" % [duel.wave, kills]
		extra = ("NEW RECORD" if kills > missions.previous else "BEST %d" % missions.previous) if missions.previous else ""
	elif missions.id >= 0:
		time = _clock(board.LIMITS[missions.id] - now)
		tally = "%s   %d / %d" % [board.UNITS[missions.id].to_upper(), missions.progress(), board.GOALS[missions.id]]
		extra = ""
	else:
		time = _clock(now)
		tally = "RANGE   %d / %d" % [cannon.training.score(now), cannon.training.total()] if cannon.training.visible else ""
		extra = ""
	var lock = cannon.sight.targets
	target = ""
	if lock._selection and cannon.sight.visible:
		target = "%s   %s" % [lock._selection.label.to_upper(), lock._selection.range_text()]
	_shoot = lock.shoot and cannon.sight.visible
	_centre = lock.ring_center if lock.radius > 0 else size * Vector2(.5, .36 if game.jet.visible else .5)
	var camera: Camera3D = game.camera
	var way: Vector3 = plane.path() if plane.aero else (Vector3.UP * plane.climb + _level(plane)).normalized()
	var ahead: Vector3 = plane.position + way * 3000
	_path = Vector2(-100, -100) if camera.is_position_behind(ahead) else camera.unproject_position(ahead)
	queue_redraw()


func _level(plane: RefCounted) -> Vector3:
	var nose: Vector3 = -plane.attitude().z
	nose.y = 0
	return nose.normalized() * sqrt(maxf(1, plane.speed * plane.speed - plane.climb * plane.climb))


func _threats(duel, now: float) -> void:
	alert = ""
	caution = ""
	incoming.clear()
	damage = 0
	if duel:
		alert = ["", "WARNING", "MISSILE ALERT"][duel.warning()]
		damage = duel.hull.FULL - duel.hull.condition(now)
		if duel.hull.lost < INF:
			caution = "AIRCRAFT LOST   EJECT"
		elif duel.hull.burning(now):
			caution = "ENGINE FIRE   THROTTLE IDLE"
		for shot in duel.threats.incoming():
			var offset: Vector3 = (shot.place - duel.arena.position).rotated(Vector3.UP, -_course)
			incoming.append(atan2(offset.x, -offset.z))
	ink = GREEN if alert.is_empty() else RED


func _stores(cannon: Node, duel) -> void:
	rows.clear()
	var left := func(count: int) -> String: return "∞" if cannon.endless else str(count)
	rows.append(["GUN", left.call(cannon.rounds.ammo) if cannon.fitted() else "---", cannon.mode == cannon.Weapon.GUN])
	for mode in [cannon.Weapon.SHORT, cannon.Weapon.LONG, cannon.Weapon.MAVERICK]:
		if duel and not duel.carries(mode):
			continue
		rows.append([cannon.profile(mode).name.to_upper(), left.call(cannon.stock[mode]) if cannon.stock.has(mode) else "∞", cannon.mode == mode])
	if duel:
		rows.append(["FLR", left.call(duel.flares), false])
		rows.append(["CHF", left.call(duel.chaff), false])
		rows.append(["DMG", "%d%%" % roundi(damage), false])


# Place everything around the jet, nose up, on a scope from -1 to 1.
func _scope(game: Node, cannon: Node, duel, now: float) -> void:
	blips.clear()
	if cannon.training.visible:
		var locked: int = cannon.sight.targets.locked if cannon.sight.visible else -1
		for i in cannon.training.targets.size():
			var item: Field.Target = cannon.training.targets[i]
			if item.destroyed > now and item.visible:
				var surface := item.kind != Field.DRONE
				# Armies on the ground: only the enemy's, and only what the scope reaches.
				if surface and duel and (item.friend or item.station.distance_to(game.plane.position) > RADAR):
					continue
				var pose := item.pose(now)
				_blip(pose.origin, pose.basis, {"surface": surface, "ally": item.friend, "locked": i == locked})
	for jet in game.formation.wingmen.jets:
		_blip(jet.position, jet.basis, {"ally": true})
	if duel:
		for shot in duel.threats.incoming():
			_blip(shot.place, Basis.looking_at(shot.velocity), {"missile": true})


func _blip(place: Vector3, frame: Basis, about: Dictionary) -> void:
	var jet: Vector3 = get_parent().get_parent().plane.position
	var offset := (place - jet).rotated(Vector3.UP, -_course)
	var at := Vector2(offset.x, offset.z) / (RADAR / (1 + OWN)) + Vector2(0, OWN)
	var reach := maxf(absf(at.x), absf(at.y))
	var blip := {"at": at, "heading": wrapf(_course + atan2(-frame.z.x, frame.z.z), -PI, PI),
		"beyond": reach > 1, "surface": false, "ally": false, "missile": false, "locked": false}
	if reach > 1:
		# Slide along the line of sight to the rim, not into a corner.
		var own := Vector2(0, OWN)
		var way := at - own
		var share := INF
		for axis in 2:
			if way[axis] != 0:
				share = minf(share, (signf(way[axis]) - own[axis]) / way[axis])
		blip.at = own + way * share
	blip.merge(about, true)
	blips.append(blip)


func _news(cannon: Node, now: float) -> void:
	message = ""
	var latest := now - NEWS
	for shot in cannon.missiles.shots:
		if shot.resolved and shot.lured < INF and shot.end >= latest and shot.target.destroyed > shot.end:
			message = "MISSED"
			latest = shot.end
	var hits: Array[Dictionary] = cannon.rounds.hits
	for i in range(hits.size() - 1, -1, -1):
		var hit := hits[i]
		if hit.time < latest:
			break
		if hit.has("target_id") and not hit.has("enemy"):
			message = "DESTROYED" if hit.surface == "explosion" else "HIT"
			if hit.surface == "explosion":
				break


func _draw() -> void:
	var s := clampf(size.y / 900, .85, 1.65)
	var pen := Stroke.new()
	var margin := minf(64, size.x * .035) * s
	_header(pen, Vector2(margin, 44 * s), s)
	if instruments:
		_tapes(pen, s)
	_radar(pen, Rect2(margin, size.y - margin * .7 - 190 * s, 190 * s, 190 * s), s)
	_weapons(pen, Vector2(size.x - margin, size.y - margin * .7), s)
	_warn(pen, s)


func _header(pen: Stroke, p: Vector2, s: float) -> void:
	for text in ["TIME     " + time, tally, extra, "TARGET   " + target if target else ""]:
		if text:
			pen.text(p + Vector2(0, 14 * s), text, 13 * s)
			p.y += 25 * s
	pen.flush(self, ink, s)


func _tapes(pen: Stroke, s: float) -> void:
	var reach := minf(275 * s, size.x * .35)
	var y := size.y * .47
	for side in [-1, 1]:
		var x: float = size.x * .5 + side * reach
		var tip: float = x - side * 14 * s
		var outer: float = x + side * 78 * s
		pen.path([Vector2(tip, y), Vector2(x, y - 15 * s), Vector2(outer, y - 15 * s), Vector2(outer, y + 15 * s), Vector2(x, y + 15 * s)], true)
		pen.text(Vector2(outer, y - 23 * s), "SPEED" if side < 0 else "ALT", 11 * s, 0.0 if side < 0 else 1.0)
		pen.text(Vector2(x + side * 39 * s, y + 8 * s), str(_speed if side < 0 else _height), 16 * s, .5)
		pen.text(Vector2(outer, y + 32 * s), "KT" if side < 0 else "FT", 9 * s, 0.0 if side < 0 else 1.0)
	if _loads:
		pen.text(Vector2(size.x * .5 - reach - 78 * s, y + 52 * s), _loads, 11 * s)
	# Where the jet is going, not where it points.
	if Rect2(Vector2.ZERO, size).has_point(_path):
		pen.arc(_path, 5 * s, 0, TAU, 16)
		for way in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP]:
			pen.line(_path + way * 5 * s, _path + way * (15 if way.y == 0 else 11) * s)
	pen.flush(self, ink, s)


func _radar(pen: Stroke, frame: Rect2, s: float) -> void:
	var half := frame.size * .5
	var middle := frame.get_center()
	var own := middle + Vector2(0, OWN) * half
	draw_rect(frame, Color(.01, .07, .04, .58) if ink == GREEN else Color(.1, .02, .015, .58))
	pen.box(frame)
	pen.flush(self, ink, s)
	# Field of view, range rings and a compass that turns with the jet.
	for side in [-1, 1]:
		pen.line(own, own + Vector2(side, -1.3) * half.x * .77)
	pen.line(Vector2(frame.position.x, own.y), Vector2(frame.end.x, own.y))
	pen.line(Vector2(own.x, frame.position.y), Vector2(own.x, frame.end.y))
	var ring := half.x * .68
	pen.arc(own, ring, 0, TAU, 40)
	pen.arc(own, ring * .5, 0, TAU, 28)
	pen.flush(self, Color(ink, .34), s, 1.1)
	for i in 4:
		var way := Vector2.UP.rotated(_course + i * PI / 2)
		pen.text(own + way * (ring + 9 * s) + Vector2(0, 4.5 * s), "NESW"[i], 9 * s, .5)
	pen.text(frame.position + Vector2(6, 14) * s, "%d KM" % roundi(RADAR / 1000), 8 * s)
	pen.flush(self, Color(ink, .85), s, 1.2)
	draw_colored_polygon(PackedVector2Array([own + Vector2(0, -9) * s, own + Vector2(5.5, 7) * s, own + Vector2(0, 3.5) * s, own + Vector2(-5.5, 7) * s]), GREEN)
	for blip in blips:
		_mark(pen, middle + blip.at * (half - Vector2.ONE * 6 * s), blip, s)


func _mark(pen: Stroke, p: Vector2, blip: Dictionary, s: float) -> void:
	var color := ALLY if blip.ally else (RED if blip.locked else PALE)
	if blip.missile:
		var way := Vector2.UP.rotated(blip.heading)
		draw_line(p - way * 9 * s, p + way * 4 * s, RED, 3 * s, true)
		draw_circle(p + way * 4 * s, 2.6 * s, PALE, true, -1, true)
		return
	if blip.locked and fposmod(_blink, .4) > .26:
		return
	if blip.beyond:
		color.a = .7
	if blip.surface:
		draw_rect(Rect2(p - Vector2.ONE * 3 * s, Vector2.ONE * 6 * s), color, false, 1.6 * s)
		return
	var shape := PackedVector2Array()
	for corner in [Vector2(0, -8.5), Vector2(5.4, 6), Vector2(0, 3), Vector2(-5.4, 6)]:
		shape.append(p + corner.rotated(blip.heading) * s * (.75 if blip.beyond else 1.0))
	draw_colored_polygon(shape, color)
	if blip.locked:
		pen.arc(p, 10 * s, 0, TAU, 20)
		pen.flush(self, RED, s, 1.2)


func _weapons(pen: Stroke, corner: Vector2, s: float) -> void:
	var low := []
	var width := 148 * s
	var y := corner.y - 116 * s - rows.size() * 23 * s
	for row in rows:
		y += 23 * s
		if row[0] == "FLR":
			y += 7 * s
			pen.line(Vector2(corner.x - width, y - 21 * s), Vector2(corner.x, y - 21 * s))
		if row[1] == "0" or (row[0] == "DMG" and damage >= 30):
			low.append([y, row])
			continue
		_row(pen, corner.x, width, y, row, s)
	pen.flush(self, ink, s)
	for item in low:
		_row(pen, corner.x, width, item[0], item[1], s)
	pen.flush(self, RED if damage >= 60 else AMBER, s)
	var middle := Vector2(corner.x - width * .5, corner.y - 48 * s)
	var outline := PackedVector2Array()
	for point in JET:
		outline.append(middle + point * 92 * s)
	for i in range(JET.size() - 1, 0, -1):
		outline.append(middle + JET[i] * Vector2(-1, 1) * 92 * s)
	var health := ink if damage < 30 else (AMBER if damage < 60 else RED)
	draw_colored_polygon(outline, Color(health, .22 + .3 * float(damage >= 60 and fposmod(_blink, .5) < .25)))
	pen.path(outline, true)
	pen.flush(self, health, s, 1.3)
	# Throttle on the left, airframe left on the right.
	for gauge in [[-1, throttle, ink], [1, 1 - damage / 100, health]]:
		var x: float = middle.x + gauge[0] * 52 * s
		var rail := Rect2(x - 3 * s, middle.y - 34 * s, 6 * s, 68 * s)
		var level: float = 68 * s * clampf(gauge[1], 0, 1)
		draw_rect(Rect2(rail.position.x, rail.end.y - level, 6 * s, level), Color(gauge[2], .75))
		pen.box(rail)
		pen.text(Vector2(x, rail.end.y + 14 * s), "THR" if gauge[0] < 0 else "HULL", 7.5 * s, .5)
	pen.flush(self, ink, s, 1.1)


func _row(pen: Stroke, right: float, width: float, y: float, row: Array, s: float) -> void:
	if row[2]:
		pen.text(Vector2(right - width - 17 * s, y), ">", 13 * s)
	pen.text(Vector2(right - width, y), row[0], 13 * s)
	pen.text(Vector2(right, y), row[1], 13 * s, 1)


func _framed(pen: Stroke, centre: Vector2, words: String, height: float, s: float, color: Color) -> void:
	var room := Vector2(Stroke.width(words, height) + 24 * s, height + 16 * s)
	draw_rect(Rect2(centre - room * .5, room), Color(0, .02, .02, .38))
	pen.box(Rect2(centre - room * .5, room))
	pen.text(centre + Vector2(0, height * .5), words, height, .5)
	pen.flush(self, color, s, 1.8)


func _warn(pen: Stroke, s: float) -> void:
	var beat := fposmod(_blink, .36) < .24
	var top := Vector2(size.x * .5, maxf(78 * s, _centre.y - 212 * s))
	if size.x < 1150 * s:
		top.y = maxf(top.y, 158 * s) # Below the header, which reaches the middle of a narrow window.
	if alert == "WARNING" or (alert and beat):
		_framed(pen, top, alert, 17 * s, s, RED)
	if caution and fposmod(_blink, .8) < .6:
		_framed(pen, top + Vector2(0, 44 * s), caution, 12 * s, s, AMBER)
	if message:
		pen.text(_centre + Vector2(0, 236 * s), message, 20 * s, .5)
		pen.flush(self, RED if message == "DESTROYED" else GREEN, s, 2)
	if _shoot:
		_framed(pen, _centre + Vector2(0, 196 * s), "SHOOT", 15 * s, s, GREEN)
	for bearing in incoming:
		# Chevrons between the reticle and the edge, on the side to look at.
		var way := Vector2.UP.rotated(bearing)
		var across := way.orthogonal()
		for i in 3:
			if fposmod(_blink * 4 - i, 3) < 1.6:
				var tip := size * .5 + way * (232 + 15 * i) * s
				pen.path([tip - way * 11 * s + across * 22 * s, tip, tip - way * 11 * s - across * 22 * s])
	pen.flush(self, RED, s, 3)
