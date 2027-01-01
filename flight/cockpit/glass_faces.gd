extends "res://flight/cockpit/viper_faces.gd"
## What the A-10 and the Hornet share: a combiner whose symbols stay on the world, and
## number drums for the instruments.
const COMBINER := Rect2(0, 0, 512, 612)
## Where the glass stands, in metres from the pilot's design eye.
const GLASS := Vector3(0, -.004, -.750)
const LEAN := atan(56.0 / 232.0) # The top leans toward the pilot.
const SCALE := 2560.0 # Pixels per metre of glass.
const ALPHA_SIGN := [Vector2(8, -6), Vector2(3, 3), Vector2(-2, 6), Vector2(-6, 3), Vector2(-6, -3), Vector2(-2, -6), Vector2(3, -3), Vector2(8, 6)]


## Reading of a printed scale, given its points in order.
static func read(points: Array, value: float) -> float:
	for i in range(1, points.size()):
		if value <= points[i][0]:
			return remap(maxf(value, points[0][0]), points[i - 1][0], points[i][0], points[i - 1][1], points[i][1])
	return points[-1][1]


## Pixel of the combiner, from its middle, that covers a direction of the aircraft frame
## for an eye at this place. The symbols therefore stay on the world when the head moves.
static func project(way: Vector3, eye := Vector3.ZERO) -> Vector2:
	var up := Vector3(0, cos(LEAN), sin(LEAN))
	var normal := Vector3(0, -sin(LEAN), cos(LEAN))
	var fall := way.dot(normal)
	if fall > -.05:
		return Vector2.INF
	var spot := eye + way * ((GLASS - eye).dot(normal) / fall) - GLASS
	return Vector2(spot.x, -spot.dot(up)) * SCALE


func _on_glass(way: Vector3) -> Vector2:
	return project(way, see.eye)


# Where the jet is going.
func _marker(at: Vector2) -> void:
	_pen.arc(at, 9, 0, TAU, 24)
	for way: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP]:
		_pen.line(at + way * 9, at + way * (27 if way.y == 0 else 20))


func _alpha_sign(at: Vector2) -> void:
	for i in ALPHA_SIGN.size() - 1:
		_pen.line(at + ALPHA_SIGN[i], at + ALPHA_SIGN[i + 1])


# Every bar lies at its true angle above or below the world's horizon. `arm` is its half length.
func _ladder(reach := Vector2(190, 262), arm := 104.0) -> void:
	var gap := (arm - 32) / 4 # From dash to dash in the bars below the horizon,
	var space := gap * 7 / 18 # and how much of it stays open.
	var level := Vector3(sin(see.heading + atan2(see.path.x, -see.path.z)), 0, 0)
	level.z = -cos(see.heading + atan2(see.path.x, -see.path.z))
	var home := see.frame.transposed()
	var tilt := Vector2.RIGHT.rotated(panel.bank)
	var nearest := roundi(rad_to_deg(asin(clampf((see.frame * see.path).y, -1, 1))) / 5)
	for i in range(maxi(-17, nearest - 3), mini(17, nearest + 3) + 1):
		var angle := deg_to_rad(i * 5)
		var at := _on_glass(home * (level * cos(angle) + Vector3.UP * sin(angle)))
		if at == Vector2.INF or absf(at.y) > reach.y or absf(at.x) > reach.x:
			continue
		var down := tilt.orthogonal() * -1
		for s in [-1, 1]:
			var end := arm * 75 / 52 if i == 0 else arm
			if i < 0:
				for dash in 4:
					_pen.line(at + tilt * s * (36 + dash * gap), at + tilt * s * (36 + (dash + 1) * gap - space))
			else:
				_pen.line(at + tilt * s * 36, at + tilt * s * end)
			if i:
				_pen.line(at + tilt * s * end, at + tilt * s * end + down * signi(i) * 10)
				var words := "%02d" % absi(i * 5)
				var spot: Vector2 = at + tilt * s * (end + 17)
				_symbols(spot.x, spot.y, words, 15)
	_pen.flush(self, GREEN, 1, 2.6)


func _break_away() -> void:
	if not panel.sink_warning:
		return
	for s in [-1, 1]:
		_pen.line(Vector2(-110 * s, -110), Vector2(110 * s, 110))
	_pen.flush(self, GREEN, 1, 5)
	_symbols(0, -150, "PULL UP", 26)
	_pen.flush(self, GREEN, 1, 3.4)


func _drum(face: Rect2, words: String, px: int, back := Color("101314"), tone := Color.TRANSPARENT) -> void:
	draw_set_transform(face.position)
	draw_rect(Rect2(Vector2.ZERO, face.size), back)
	var wide := face.size.x / words.length()
	for i in words.length():
		if i:
			_line(Vector2(i * wide, 0), Vector2(i * wide, face.size.y), Color(0, 0, 0, .7), 2)
		_text((i + .5) * wide, face.size.y * .5, words[i], px, tone if tone.a > 0 else ink)
	draw_rect(Rect2(0, 0, face.size.x, face.size.y * .16), Color(0, 0, 0, .45))
	draw_rect(Rect2(0, face.size.y * .84, face.size.x, face.size.y * .16), Color(0, 0, 0, .45))


## Fighters whose radar sweeps over this jet, with the most dangerous one first.
func hunters() -> Array:
	var found := see.contacts.filter(func(contact) -> bool:
		if contact.kind != Picture.HOSTILE or contact.speed <= 0 or contact.distance > 40000:
			return false
		var home := wrapf(contact.course - see.heading - contact.bearing + PI, -PI, PI)
		return contact.hunting or absf(home) < 1.05)
	found.sort_custom(func(a, b) -> bool: return a.distance < b.distance if a.hunting == b.hunting else a.hunting)
	return found
