extends "res://flight/cockpit/glass_faces.gd"
## One transparent texture for the MiG-21bis: the net and the ring of its gunsight, the tape of the
## horizon, the counter of the distance and the channel of the radio.
const Sight := preload("res://flight/cockpit/fulcrum_sight.gd")
const ATTITUDE := Rect2(0, 0, 400, 624)
const DISTANCE := Rect2(404, 0, 340, 132)
const CHANNEL := Rect2(750, 0, 168, 132)
const SIGHT := Rect2(404, 136, 614, 500)
const SHEET := Vector2i(1020, 640)
## The symbols lie on this upright plane behind the slanted glass of the sight.
const PLATE := Vector3(.0047, -.010, -.600)
const FINE := 4096.0 # Pixels per metre there,
const MIL := .600 * FINE * .001 # and per thousandth of its distance.
const GLOW := Color("e4f25c")
const GROUND_ANGLE := 40 # Thousandths below the nose for a weapon against the ground.
const RING := 14.0 # Half the ring around the dot, thousandths, without a target.
const SPAN := 12.0 # Metres between the wing tips of a target.
const NET := [60, 100] # Thousandths from the middle to its dashed arcs.
const DEGREE_ := 6.0 # Pixels of the tape.
const PALE := Color("e9e6d6")
const SKY := Color("cfcbb6")
const EARTH := Color("15181a")
const BACK := Color("0b0d0e")

var lead := Vector3.FORWARD # Where the sight puts its dot, in the aircraft frame.


## Angle of the dot below the nose, in thousandths.
static func depression(now: Picture) -> int:
	return GROUND_ANGLE if Sight.mode(now) == "ЗЕМЛЯ" else 0


## Half the ring around the dot: the gun makes it fit the wings of the target.
static func ring(now: Picture) -> float:
	if now.weapon != "GUN" or not now.target:
		return RING
	return clampf(SPAN * 500 / maxf(now.target.distance, 1), 7, 40)


func _on_glass(way: Vector3) -> Vector2:
	if way.z > -.05:
		return Vector2.INF
	var spot := see.eye + way * ((PLATE.z - see.eye.z) / way.z) - PLATE
	return Vector2(spot.x, -spot.y) * FINE


func _draw() -> void:
	var power := panel.powered
	_horizon(power)
	draw_set_transform(Vector2.ZERO)
	draw_rect(DISTANCE, BACK)
	_drum(DISTANCE.grow_individual(-10, -12, -10, -12), "%03d" % (_far() if power else 0), 100, BACK, PALE)
	draw_rect(CHANNEL, BACK)
	_text(CHANNEL.get_center().x, CHANNEL.get_center().y, "7", 116, PALE)
	if power:
		_net()
		_dot()


# Kilometres to the destination.
func _far() -> int:
	var goal := Sight.Page.goal(see)
	return clampi(roundi(Sight.Page.way_to(see, goal).y / 1000), 0, 999) if goal != Vector2.INF else 0


# --- Gunsight --------------------------------------------------------------------------------

# A way down from the middle of the net, turned clockwise, in thousandths.
func _mils(far: float, degrees := 0.0) -> Vector2:
	return Vector2.DOWN.rotated(deg_to_rad(degrees)) * far * MIL


# The net is fixed to the nose: a ladder up and down, a short bar, rungs along two slanted lines and
# the arcs at 60 and 100 thousandths.
func _net() -> void:
	draw_set_transform(SIGHT.get_center())
	var at := _on_glass(Vector3.FORWARD)
	if at == Vector2.INF:
		return
	_pen.line(at + _mils(-38), at + _mils(-7))
	_pen.line(at + _mils(16), at + _mils(NET[1]))
	for i in range(-3, 11):
		if absi(i) > 1:
			var half := 5.0 if i % 5 == 0 else 2.6
			_pen.line(at + _mils(i * 10) + Vector2(-half * MIL, 0), at + _mils(i * 10) + Vector2(half * MIL, 0))
	for s in [-1, 1]:
		_pen.line(at + Vector2(s * 6 * MIL, 0), at + Vector2(s * 21 * MIL, 0))
		for far in [21, 40]:
			_pen.line(at + Vector2(s * far, -3.4) * MIL * Vector2(1, 1), at + Vector2(s * far, 3.4) * MIL)
		_pen.arc(at, NET[0] * MIL, (0.0 if s > 0 else PI) - .16, (0.0 if s > 0 else PI) + .16, 8)
		# Slanted lines with their rungs.
		var way := _mils(1, s * 45)
		_pen.line(at + way * 30, at + way * 106)
		for far in [NET[0], 106]:
			_pen.line(at + way * far - way.orthogonal() * 4, at + way * far + way.orthogonal() * 4)
		for near in NET: # Crosses where the steeper pair of lines would meet the arcs.
			var lean := _mils(1, s * 22)
			_pen.line(at + lean * (near - 9), at + lean * (near + 6))
			_pen.line(at + lean * near - lean.orthogonal() * 4, at + lean * near + lean.orthogonal() * 4)
	for far: float in NET:
		for i in 6:
			var from := PI / 2 + (i - 3) * .36 + .07
			_pen.arc(at, far * MIL, from, from + .22, 6)
	for far in [11.5, 26.5]:
		for turn in [45, -45]:
			_pen.line(at + _mils(far) - _mils(2.4, turn), at + _mils(far) + _mils(2.4, turn))
	_pen.flush(self, GLOW.darkened(.1), 1, 2.6)


# A dot in a ring of eight lozenges. Fixed to the nose, but for the guns and for weapons against the
# ground. The small cross lies on the target that the radar holds.
func _dot() -> void:
	var room := SIGHT.size * .5 - Vector2(20, 20)
	var at := _on_glass(lead)
	if at == Vector2.INF:
		return
	at = at.clamp(-room, room)
	draw_circle(at, 4.2, GLOW, true, -1, true)
	var far := ring(see) * MIL
	for i in 8:
		var way := Vector2.UP.rotated(i * TAU / 8)
		var side := way.orthogonal() * 3.4
		draw_colored_polygon(PackedVector2Array([at + way * (far - 11), at + way * far + side, at + way * (far + 11), at + way * far - side]), GLOW)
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

# A tape that only moves with the nose: cream above, black below. The aircraft on it is part of the
# model. Without power it hangs askew.
func _horizon(power: bool) -> void:
	var half := ATTITUDE.size * .5
	draw_set_transform(ATTITUDE.get_center())
	var pitch := rad_to_deg(panel.pitch) if power else -14.0
	var level := clampf(pitch * DEGREE_, -half.y, half.y)
	draw_rect(Rect2(-half, half * 2), EARTH)
	draw_rect(Rect2(-half.x, -half.y, half.x * 2, level + half.y), SKY)
	draw_line(Vector2(-half.x, level), Vector2(half.x, level), PALE, 4)
	for i in range(-18, 19):
		var y := (pitch - i * 5) * DEGREE_
		if i == 0 or absf(y) > half.y:
			continue
		var tone := Color("1b1f20") if i > 0 else PALE
		if i % 2:
			for s in [-1, 1]:
				draw_line(Vector2(s * 20, y), Vector2(s * 52, y), tone, 3, true)
			continue
		for s in [-1, 1]:
			_text(s * 74, y, str(absi(i * 5)), 36, tone)
			draw_line(Vector2(s * 12, y), Vector2(s * 46, y), tone, 4, true)
