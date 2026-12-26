extends "res://flight/cockpit/glass_faces.gd"
## One transparent texture for the Su-15TM: the gunsight, the tape of the horizon, the counters of
## fuel and distance, the flags of the oxygen and what the radios are tuned to.
const Sight := preload("res://flight/cockpit/fulcrum_sight.gd")
const Systems := preload("res://flight/cockpit/flagon_systems.gd")
const ATTITUDE := Rect2(0, 0, 460, 440)
const SIGHT := Rect2(0, 444, 426, 557)
const FUEL := Rect2(464, 0, 264, 150)
const BREATH := Rect2(464, 154, 208, 104)
const DISTANCE := Rect2(464, 262, 240, 90)
const RADIO := Rect2(464, 356, 240, 72)
const NAVSET := Rect2(464, 432, 238, 84)
const SHEET := Vector2i(732, 1004)
## Where the glass of the sight stands, upright. It hangs higher than the eyes look.
const PLATE := Vector3(0, .026, -.4555)
const FINE := 4096.0 # Pixels per metre of that glass,
const MIL := .4555 * FINE * .001 # and per thousandth of its distance.
const GLOW := Color("ff8a3c")
const GROUND_ANGLE := 35 # Thousandths below the nose for a weapon against the ground.
const RINGS := [28, 52] # Thousandths.
const DEGREE_ := 6.0 # Pixels of the tape.
const PALE := Color("e8ebe6")
const SKY := Color("a9b3ae")
const EARTH := Color("15181a")
const BACK := Color("0b0d0e")

var testing := false # Every light on.
var lead := Vector3.FORWARD # Where the sight puts its ring, in the aircraft frame.


## Angle of the ring below the nose, in thousandths.
static func depression(now: Picture) -> int:
	return GROUND_ANGLE if Sight.mode(now) == "ЗЕМЛЯ" else 0


func _on_glass(way: Vector3) -> Vector2:
	if way.z > -.05:
		return Vector2.INF
	var spot := see.eye + way * ((PLATE.z - see.eye.z) / way.z) - PLATE
	return Vector2(spot.x, -spot.y) * FINE


func _draw() -> void:
	ink = Color("b8ebd9") if panel.night else PALE
	var power := panel.powered
	_horizon(power)
	_counters(power)
	if power:
		_reticle()


# --- Gunsight --------------------------------------------------------------------------------

# A dot in two rings of light. Fixed to the nose, but for the guns and for weapons against the
# ground. The small cross lies on the target that the radar holds.
func _reticle() -> void:
	draw_set_transform(SIGHT.get_center())
	var room := SIGHT.size * .5 - Vector2(24, 24)
	var at := _on_glass(lead)
	if at == Vector2.INF:
		return
	at = at.clamp(-room, room)
	draw_circle(at, 3.4, GLOW, true, -1, true)
	for i in 4:
		var way := Vector2.UP.rotated(i * PI / 2)
		_pen.line(at + way * RINGS[0] * MIL * .34, at + way * RINGS[1] * MIL)
	_pen.arc(at, RINGS[0] * MIL, 0, TAU, 64)
	for i in 12:
		_pen.arc(at, RINGS[1] * MIL, (i + .14) * TAU / 12, (i + .86) * TAU / 12, 6)
	_pen.flush(self, GLOW, 1, 2.8)
	if not see.target or not see.nav.armed or not see.nav.radar:
		return
	var mark := _on_glass((see.frame.transposed() * (see.target.place - see.position)).normalized())
	if mark == Vector2.INF:
		return
	mark = mark.clamp(-room, room)
	for turn in [PI / 4, -PI / 4]:
		var way := Vector2.RIGHT.rotated(turn) * 13
		_pen.line(mark - way, mark + way)
	if see.shoot:
		_pen.arc(mark, 20, 0, TAU, 28)
	_pen.flush(self, GLOW.lightened(.3), 1, 3.6)


# --- Horizon ---------------------------------------------------------------------------------

# A tape that only moves with the nose: grey above, black below. The aircraft on it is part of the
# model. Without power it hangs askew.
func _horizon(power: bool) -> void:
	var half := ATTITUDE.size * .5
	draw_set_transform(ATTITUDE.position + half + Vector2(0, 10)) # The axis of the round window.
	var pitch := rad_to_deg(panel.pitch) if power else -17.0
	var level := clampf(pitch * DEGREE_, -half.y - 10, half.y)
	draw_rect(Rect2(-half.x, -half.y - 10, half.x * 2, half.y * 2), EARTH)
	draw_rect(Rect2(-half.x, -half.y - 10, half.x * 2, level + half.y + 10), SKY)
	draw_line(Vector2(-half.x, level), Vector2(half.x, level), PALE, 4)
	for i in range(-17, 18):
		var y := (pitch - i * 5) * DEGREE_
		if i == 0 or absf(y) > half.y:
			continue
		var tone := Color("1b1f20") if i > 0 else PALE
		if i % 2:
			for s in [-1, 1]:
				draw_line(Vector2(s * 16, y), Vector2(s * 34, y), tone, 3, true)
			continue
		_text(0, y, str(absi(i * 5)), 38, tone)
		for s in [-1, 1]:
			draw_line(Vector2(s * 34, y), Vector2(s * 66, y), tone, 4, true)
	if not power: # The flag of the gyro.
		draw_rect(Rect2(60, -96, 74, 40), RED)
		_text(97, -76, "АГД", 30, Color("2a0c08"))


# --- Counters --------------------------------------------------------------------------------

func _counters(power: bool) -> void:
	var jet: Systems = see.systems
	for face: Rect2 in [FUEL, BREATH, DISTANCE, RADIO, NAVSET]:
		draw_set_transform(Vector2.ZERO)
		draw_rect(face, BACK)
	_drum(FUEL.grow_individual(-10, -20, -10, -20), "%04d" % (roundi(jet.fuel / 10) * 10 if power else 0), 88, BACK, ink)
	var goal := Sight.Page.goal(see)
	var far := Sight.Page.way_to(see, goal).y / 1000 if goal != Vector2.INF else 0.0
	_drum(DISTANCE.grow_individual(-6, -8, -6, -8), "%03d" % (clampi(roundi(far), 0, 999) if power else 0), 66, BACK, ink)
	_drum(RADIO, "%02d" % (1 + see.nav.route.size() % 20), 56, BACK, ink) # The channel of the ground controller.
	_drum(NAVSET, "2914", 60, BACK, ink)
	# Two lobes turn white with every breath.
	draw_set_transform(BREATH.get_center())
	var breath := smoothstep(.1, .5, sin(see.now * 1.7))
	for s in [-1, 1]:
		draw_rect(Rect2(s * 46 - 34, -40, 68, 80), Color("23282a"))
		draw_rect(Rect2(s * 46 - 34, -40 * breath, 68, 80 * breath), PALE)


## Fighters whose radar sweeps over this jet, with the most dangerous one first.
func hunters() -> Array:
	var found := see.contacts.filter(func(contact) -> bool:
		if contact.kind != Picture.HOSTILE or contact.speed <= 0 or contact.distance > 40000:
			return false
		var home := wrapf(contact.course - see.heading - contact.bearing + PI, -PI, PI)
		return contact.hunting or absf(home) < 1.05)
	found.sort_custom(func(a, b) -> bool: return a.distance < b.distance if a.hunting == b.hunting else a.hunting)
	return found


## The lamp of the warning receiver that shows a direction.
static func quarter(bearing: float) -> String:
	return "SPO " + ("F" if absf(bearing) < PI / 2 else "R") + ("L" if bearing < 0 else "R")
