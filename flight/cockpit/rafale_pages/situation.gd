extends "res://flight/cockpit/rafale_pages/signs.gd"
## The display in the middle: everything around the jet, heading up, on black glass that narrows
## downward. The keys at its edges choose what is drawn. Below the arc stand a close-up of what is near,
## and the same contacts from the side, height against distance.
const PAGE := Vector2(768, 834)
const NARROW := .17 # How much of its width the glass has lost at its foot.
const TIGHT := [Vector2(384, 372), 292.0] # Middle and radius of the rose above the strip,
const WIDE := [Vector2(384, 420), 284.0] # and when it has the whole glass.
const CUT := 504.0 # The arc ends here,
const STRIP := 538.0 # and here the strip begins.
const NEAR := [Vector2(204, 692), 104.0]
const SPLIT := 330.0
const SIDE := Rect2(382, 576, 292, 204) # Height against distance.
const RADAR := 60.0 # Degrees that the radar looks to each side,
const OPTICS := 34.0 # and the optical sensor.
const CEILINGS := [2000, 5000, 10000, 20000, 40000, 60000] # Feet.
const STEPS := 30 # Points of the ground in the side view.
## The keys, from the top: at the left, then at the right.
const EDGE_KEYS := ["PIC", "TD", "EW", "SRV", "MAP", "FPL", "ZON", "MIS", "WDE", "RNG"]
const KEY := Vector2(58, 34)
const FIRST := 300.0
const PITCH := 42.0


## Half the width of the glass at some height of the page.
static func half(y: float) -> float:
	return PAGE.x * .5 * (1 - NARROW * y / PAGE.y)


## Where a key stands.
static func box(index: int) -> Rect2:
	var y := FIRST + index % 5 * PITCH
	var edge := half(y + KEY.y) - 8
	return Rect2(Vector2(PAGE.x * .5 - edge if index < 5 else PAGE.x * .5 + edge - KEY.x, y), KEY)


## The key under a point of the page, or -1.
static func hit(at: Vector2) -> int:
	for i in EDGE_KEYS.size():
		if box(i).grow(4).has_point(at):
			return i
	return -1


static func middle(layers: Dictionary) -> Array:
	return WIDE if layers.WDE else TIGHT


static func show(on: Control, pen: Stroke, see: Picture, layers: Dictionary) -> void:
	var here: Vector2 = middle(layers)[0]
	var rim: float = middle(layers)[1]
	on.draw_rect(Rect2(Vector2.ZERO, PAGE), Color(NIGHT, .50 if layers.MAP else .62)) # Mute the chart under the symbols.
	_sensors(on, pen, see, here, rim)
	_arc_of_compass(on, pen, see, here, rim, layers.WDE)
	if layers.ZON:
		_fields(on, pen, see, here, rim, layers.WDE)
	if layers.FPL:
		_route(on, pen, see, here, rim)
	if layers.MIS and see.reach > 0:
		var reach := see.reach * rim / (see.nav.km * 1000.0)
		pen.arc(here, minf(reach, rim), deg_to_rad(-90 - RADAR), deg_to_rad(-90 + RADAR), 40)
		pen.flush(on, PURPLE, 1, 3)
	if see.nav.radar:
		var taken: Array[Rect2] = [Rect2(here.x - 10, here.y - 44, 20, 64)] # The jet itself stands there.
		if see.target:
			_track(on, pen, see, see.target, here, rim, layers, taken) # Its words come first.
		for i in 12: # The numbers of the rose.
			taken.append(Rect2(here + Vector2.UP.rotated(i * TAU / 12 - see.heading) * (rim - 34) - Vector2.ONE * 15, Vector2.ONE * 30))
		for contact in see.contacts:
			if contact != see.target:
				_track(on, pen, see, contact, here, rim, layers, taken)
	own(on, pen, here, 17)
	if not layers.WDE:
		on.draw_rect(Rect2(0, CUT + 2, PAGE.x, PAGE.y - CUT), NIGHT)
		_strip(on, pen, see, layers)
	_corners(on, pen, see, layers)


# White lines where the radar looks, and dotted ones for the optical sensor.
static func _sensors(on: Control, pen: Stroke, see: Picture, here: Vector2, rim: float) -> void:
	if see.nav.radar:
		for s in [-1, 1]:
			var way := Vector2.UP.rotated(deg_to_rad(RADAR) * s)
			pen.line(here + way * 34, here + way * rim)
		pen.flush(on, Color(PAPER, .85), 1, 2.2)
	for s in [-1, 1]:
		dotted(pen, here + Vector2.UP.rotated(deg_to_rad(OPTICS) * s) * 34, here + Vector2.UP.rotated(deg_to_rad(OPTICS) * s) * rim)
	pen.flush(on, MAGENTA, 1, 2.4)


static func _arc_of_compass(on: Control, pen: Stroke, see: Picture, here: Vector2, rim: float, whole: bool) -> void:
	var low := PI if whole else PI * .5 + asin((CUT - here.y) / rim) # Where the arc ends, from its top.
	pen.arc(here, rim, -PI * .5 - low, -PI * .5 + low, 110)
	if not whole:
		var end := Vector2.UP.rotated(low) * rim
		pen.line(here + end, here + Vector2(-end.x, end.y))
	for i in 36:
		var turn := wrapf(i * TAU / 36 - see.heading, -PI, PI)
		if absf(turn) < low:
			var way := Vector2.UP.rotated(turn)
			pen.line(here + way * rim, here + way * (rim - (18 if i % 3 == 0 else 10)) if i % 9 else here + way * (rim + 9))
	pen.flush(on, PAPER, 1, 3)
	for i in 12:
		var turn := wrapf(i * TAU / 12 - see.heading, -PI, PI)
		if absf(turn) < low - .1:
			turned(pen, here + Vector2.UP.rotated(turn) * (rim - 34), "NESW"[i / 3] if i % 3 == 0 else "%02d" % (i * 3), 22, turn)
	pen.flush(on, PAPER, 1, 2.8)
	var inner := PI if whole else PI * .5 + asin(minf(1, (CUT - here.y) / (rim * .5)))
	pen.arc(here, rim * .5, -PI * .5 - inner, -PI * .5 + inner, 64)
	pen.flush(on, OCHRE, 1, 2.6)
	# Where the jet really goes.
	var track := here + Vector2.UP.rotated(atan2(see.path.x, -see.path.z)) * rim
	pen.path([track + Vector2(-9, -15), track + Vector2(0, -2), track + Vector2(9, -15)], true)
	pen.flush(on, PAPER, 1, 2.4)


static func _fields(on: Control, pen: Stroke, see: Picture, here: Vector2, rim: float, whole: bool) -> void:
	for strip in see.nav.runways():
		var a := project(strip[0], see, here, rim)
		var b := project(strip[1], see, here, rim)
		if a.distance_to(here) < rim * 1.4 and b.distance_to(here) < rim * 1.4:
			on.draw_line(a, b, YELLOW, 4, true)
	var found := fields(see)
	for title: String in found:
		var at := project(found[title], see, here, rim)
		if absf(at.x - PAGE.x * .5) > half(at.y) - 70 or at.y < 66 or at.y > (PAGE.y - 60 if whole else CUT - 14):
			continue
		if title == "CV": # The ship, along its course.
			pen.path([at + Vector2(-6, 12), at + Vector2(-6, -8), at + Vector2(0, -16), at + Vector2(6, -8), at + Vector2(6, 12)], true)
		else:
			pen.arc(at, 8, 0, TAU, 18)
		pen.flush(on, YELLOW, 1, 2.6)
		say(on, pen, at + Vector2(14, 7), title, 16, YELLOW)


static func _route(on: Control, pen: Stroke, see: Picture, here: Vector2, rim: float) -> void:
	var last := here
	for i in see.nav.route.size():
		var at := project(see.nav.route[i], see, here, rim)
		var way := (at - last).normalized() * 11
		pen.line(last + way, at - way)
		pen.arc(at, 11, 0, TAU, 22)
		if i == 0:
			pen.arc(at, 4, 0, TAU, 10)
		pen.text(at + Vector2(17, 7), str(i + 1), 17)
		last = at
	pen.flush(on, LIME, 1, 3)


static func _track(on: Control, pen: Stroke, see: Picture, contact: Picture.Contact, here: Vector2, rim: float, layers: Dictionary, taken: Array[Rect2]) -> void:
	if contact.kind == Picture.TRAFFIC and not layers.SRV:
		return
	var at := project(Vector2(contact.place.x, contact.place.z), see, here, rim)
	var away := at - here
	var tone := shade(contact)
	if away.length() > rim:
		if contact.kind == Picture.HOSTILE: # Off the map: an arrow on the rim points the way.
			var spot := here + away.normalized() * rim
			if layers.WDE or spot.y < CUT:
				aircraft(on, spot, away.angle() + PI / 2, 13, tone)
		return
	if not layers.WDE and at.y > CUT - 8:
		return
	var way := Vector2.UP.rotated(contact.course - see.heading)
	if contact.kind == Picture.MISSILE:
		if flash(see, .3):
			pen.line(at, here)
			pen.flush(on, Color(ALARM, .6), 1, 2.6)
			aircraft(on, at, contact.course - see.heading, 15, ALARM)
		return
	if contact.kind == Picture.SURFACE:
		pen.box(Rect2(at - Vector2.ONE * 8, Vector2.ONE * 16))
		pen.flush(on, tone, 1, 3)
	else:
		if layers.EW and contact.hunting:
			var reach := THREAT * rim / (see.nav.km * 1000.0)
			on.draw_circle(at, minf(reach, rim), Color(ALARM, .12), true, -1, true)
			pen.arc(at, minf(reach, rim), 0, TAU, 48)
			dotted(pen, at, here, 14, .5)
			pen.flush(on, ALARM, 1, 2.2)
		pen.line(at + way * 9, at + way * (15 + minf(contact.speed * .07, 26)))
		pen.flush(on, tone, 1, 2.8)
		star(on, at, 12, tone)
	if contact.locked:
		pen.box(Rect2(at - Vector2.ONE * 21, Vector2.ONE * 42))
		pen.flush(on, ALARM, 1, 3)
	if layers.TD and (contact.kind != Picture.SURFACE or contact.locked):
		_label(on, pen, at + Vector2(18, -6), level(contact) if contact.kind != Picture.SURFACE else contact.label.get_slice(" ", 0), 15, taken)
		if contact.locked:
			_label(on, pen, at + Vector2(26, 16), range_text(contact.distance), 15, taken)


# Words beside a contact, unless others stand there.
static func _label(on: Control, pen: Stroke, at: Vector2, words: String, height: float, taken: Array[Rect2]) -> bool:
	var room := Rect2(at.x, at.y - height, Stroke.width(words, height), height).grow(2)
	if taken.any(func(other: Rect2) -> bool: return other.intersects(room)):
		return false
	taken.append(room)
	say(on, pen, at, words, height, PAPER)
	return true


# --- Below the arc --------------------------------------------------------------------------------

static func _strip(on: Control, pen: Stroke, see: Picture, layers: Dictionary) -> void:
	pen.line(Vector2(PAGE.x * .5 - half(STRIP) + 8, STRIP), Vector2(PAGE.x * .5 + half(STRIP) - 8, STRIP))
	pen.line(Vector2(SPLIT, STRIP), Vector2(SPLIT, PAGE.y - 16))
	pen.flush(on, PAPER, 1, 2.6)
	_near(on, pen, see, layers)
	_profile(on, pen, see, layers)


## Kilometres to the rim of the close-up.
static func close(see: Picture) -> int:
	return maxi(1, see.nav.km / 5)


static func _near(on: Control, pen: Stroke, see: Picture, layers: Dictionary) -> void:
	var here: Vector2 = NEAR[0]
	var rim: float = NEAR[1]
	for i in 36: # A chain of dashes, with a dot at every thirty degrees.
		if i % 3:
			pen.arc(here, rim, (i - .42) * TAU / 36 - see.heading, (i + .42) * TAU / 36 - see.heading, 3)
	pen.flush(on, YELLOW, 1, 2.6)
	for i in 12:
		on.draw_circle(here + Vector2.UP.rotated(i * TAU / 12 - see.heading) * rim, 2.6, YELLOW, true, -1, true)
	turned(pen, here + Vector2.UP.rotated(-see.heading) * (rim - 17), "N", 17, -see.heading)
	pen.flush(on, YELLOW, 1, 2.6)
	say(on, pen, Vector2(SPLIT - 12, STRIP + 30), str(close(see)), 22, PAPER, 1)
	var taken: Array[Rect2] = [Rect2(here.x - 9, here.y - 38, 18, 54)]
	if see.nav.radar:
		for contact in see.contacts:
			var at := here + (Vector2(contact.place.x, contact.place.z) - Vector2(see.position.x, see.position.z)).rotated(-see.heading) * rim / (close(see) * 1000.0)
			if at.distance_to(here) > rim or contact.kind == Picture.TRAFFIC and not layers.SRV:
				continue
			star(on, at, 11, shade(contact))
			if contact.kind != Picture.SURFACE and layers.TD:
				# How much higher or lower it flies, in hundreds of feet.
				var over := clampi(roundi((contact.place.y - see.position.y) * .0328084), -99, 99)
				if _label(on, pen, at + Vector2(28, 5), "%02d" % absi(over), 13, taken): # An arrow says above or below.
					var tip := at + Vector2(19, -8 if over >= 0 else 6)
					pen.path([tip, tip + Vector2(-4, 6 * (1 if over >= 0 else -1)), tip + Vector2(4, 6 * (1 if over >= 0 else -1))], true)
					pen.line(tip, tip + Vector2(0, 13 * (1 if over >= 0 else -1)))
					pen.flush(on, PAPER, 1, 1.8)
	own(on, pen, here, 14)


# The first height that holds the jet with some air above it.
static func ceiling(see: Picture) -> int:
	for feet: int in CEILINGS:
		if see.panel.altitude_ft < feet * .82:
			return feet
	return CEILINGS[-1]


static func _profile(on: Control, pen: Stroke, see: Picture, layers: Dictionary) -> void:
	var top := ceiling(see)
	var corner := Vector2(SIDE.position.x, SIDE.end.y)
	var unit := Vector2(SIDE.size.x / (see.nav.km * 1000.0), SIDE.size.y / (top * .3048))
	var place := func(away: float, height: float) -> Vector2:
		return corner + Vector2(clampf(away * unit.x, 0, SIDE.size.x), -clampf(height * unit.y, 0, SIDE.size.y))
	if see.ground.is_valid():
		var way := Vector2(sin(see.heading), -cos(see.heading))
		var skin := PackedVector2Array([corner + Vector2(SIDE.size.x, 1), corner + Vector2(0, 1)])
		for i in STEPS + 1:
			var away := i * see.nav.km * 1000.0 / STEPS
			skin.append(place.call(away, maxf(0, see.ground.call(see.position.x + way.x * away, see.position.z + way.y * away))))
		on.draw_colored_polygon(skin, EARTH)
		on.draw_polyline(skin.slice(2), OCHRE.lightened(.25), 2.6, true)
	pen.line(corner, SIDE.position)
	pen.line(corner, SIDE.end)
	for i in range(1, 5):
		var x := corner.x + SIDE.size.x * i / 4
		pen.line(Vector2(x, corner.y), Vector2(x, corner.y - 9))
	for i in range(1, 3):
		var y := corner.y - SIDE.size.y * i / 2
		pen.line(Vector2(corner.x, y), Vector2(corner.x + 9, y))
	pen.flush(on, LIME, 1, 2.8)
	for i in range(1, 5):
		var reading := see.nav.km * i / 4.0
		pen.text(Vector2(corner.x + SIDE.size.x * i / 4 - (8 if i == 4 else 0), corner.y + 26), str(snappedf(reading, .1)).trim_suffix(".0"), 17, .5)
	var here: Vector2 = place.call(0, see.position.y)
	for i in 3:
		var y := corner.y - SIDE.size.y * i / 2
		if absf(y - here.y) > 18: # The mark of the jet stands there.
			pen.text(Vector2(corner.x - 8, y + (8 if i else 2)), str(top / 200 * i), 15, 1)
	pen.flush(on, LIME, 1, 2.4)
	if see.nav.radar: # What the radar sees above and below, with the nose of the jet.
		var nose := asin(clampf(-see.frame.z.y, -1, 1))
		for angle in [-.16, .16]:
			var run := PackedVector2Array()
			for i in 13:
				var away := i * see.nav.km * 1000.0 / 12
				var height := see.position.y + tan(clampf(nose + angle, -1.2, 1.2)) * away
				if height < 0 or height > top * .3048:
					break
				run.append(place.call(away, height))
			for i in range(0, run.size() - 1):
				dotted(pen, run[i], run[i + 1])
		pen.flush(on, MAGENTA, 1, 2.2)
		for contact in see.contacts:
			if absf(contact.bearing) > deg_to_rad(RADAR) or contact.distance > see.nav.km * 1000.0 or contact.place.y > top * .3048 \
					or contact.kind == Picture.TRAFFIC and not layers.SRV:
				continue
			star(on, place.call(contact.distance, contact.place.y), 10, shade(contact))
	# Where the present path leads.
	var rise := see.panel.climb / maxf(see.speed, 1)
	var far := see.nav.km * 1000.0
	if absf(rise) > .001:
		far = minf(far, ((top * .3048 if rise > 0 else 0.0) - see.position.y) / rise)
	if far > 0:
		pen.line(here, place.call(far, see.position.y + rise * far))
		pen.flush(on, Color(LIME, .8), 1, 2.2)
	pen.path([here + Vector2(-13, -9), here, here + Vector2(-13, 9)], true)
	pen.flush(on, PAPER, 1, 2.8)


# --- Words and keys ---------------------------------------------------------------------------------

static func _corners(on: Control, pen: Stroke, see: Picture, layers: Dictionary) -> void:
	say(on, pen, Vector2(384, 42), "%03d" % degrees(see.heading), 26, PAPER, .5)
	say(on, pen, Vector2(26, 42), "SURV" if see.nav.radar else "SILENT", 23, YELLOW if see.nav.radar else AMBER)
	say(on, pen, Vector2(26, 74), "%d KM" % see.nav.km, 23, PAPER)
	say(on, pen, Vector2(742, 42), "%d KT" % see.panel.speed_kt, 23, YELLOW, 1)
	say(on, pen, Vector2(742, 74), "FL%03d" % (see.panel.altitude_ft / 100), 23, PAPER, 1)
	var guided := see.nav.guidance != "" and not see.nav.route.is_empty()
	if see.target:
		var rows := ["N%03d" % degrees(see.target.bearing + see.heading), "VC %d" % see.closure(see.target), "R %s" % range_text(see.target.distance)]
		for i in 3:
			say(on, pen, Vector2(738, 104 + i * 26), rows[i], 19, AQUA, 1)
	elif guided:
		var rows := [see.nav.guidance.get_slice(" ", 0), "B%03d" % degrees(bearing(see, see.nav.route[0])),
			"R %s" % range_text(see.nav.route[0].distance_to(Vector2(see.position.x, see.position.z)))]
		for i in 3:
			say(on, pen, Vector2(738, 104 + i * 26), rows[i], 19, LIME, 1)
	if layers.EW:
		var stocked := see.flares >= 0
		say(on, pen, Vector2(28, 104), "CHF %d" % (see.chaff if stocked else 60), 17, PAPER)
		say(on, pen, Vector2(28, 128), "FLR %d" % (see.flares if stocked else 32), 17, PAPER)
		if see.warning:
			say(on, pen, Vector2(28, 158), ["", "TRACKED", "MISSILE"][see.warning], 20, ALARM)
	keys(on, pen, see, layers)


static func keys(on: Control, pen: Stroke, see: Picture, layers: Dictionary) -> void:
	for i in EDGE_KEYS.size():
		key(on, pen, box(i), EDGE_KEYS[i] if EDGE_KEYS[i] != "RNG" else str(see.nav.km), layers.get(EDGE_KEYS[i], false), 17)
	# The range key says which way it goes on.
	var last := box(EDGE_KEYS.size() - 1)
	say(on, pen, last.position + Vector2(KEY.x * .5, KEY.y + 20), "RNG", 13, PAPER, .5)
