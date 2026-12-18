extends Control

## Instrument atlas. The six display UV islands in models/interior/build.py
## share this 1024 × 268 layout, with its origin at the bottom center.
const INK := Color("070d14")
const LIP := Color("34404b")
const AMBER := Color("ffbe54")
const MINT := Color("88f9d2")
var face := FontVariation.new()
var speed_kt: int
var altitude_ft: int
var clearance_ft: int
var heading: int
var power: int
var pitch: float
var bank: float
var climb: float
var low: bool
var sink_warning := false
var powered := true
var avionics := preload("res://flight/cockpit/avionics.gd").new()
var night: bool
var digital := false
var light: Color
var rim: Color
var origin: Vector2
var zoom: float

var deck_status := ""

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	face.base_font = ThemeDB.fallback_font
	face.variation_embolden = 0.8
	add_child(avionics)
	resized.connect(layout_map)
	layout_map()

func layout_map() -> void:
	avionics.scale = Vector2.ONE * (size.x / 1024.0)
	avionics.position = Vector2(size.x * .5, size.y) + Vector2(363, -126) * avionics.scale

func sync_systems(game: Node, has_power: bool, radar_on: bool, range_km: int) -> void:
	powered = has_power
	avionics.sync(game, powered, radar_on, range_km)

func update_flight(plane: RefCounted, clearance: float, after_dark: bool) -> void:
	speed_kt = roundi(plane.speed * 1.94384)
	altitude_ft = roundi(plane.position.y * 3.28084)
	clearance_ft = roundi(clearance * 3.28084)
	heading = wrapi(roundi(-rad_to_deg(plane.yaw)), 0, 360)
	power = roundi(plane.throttle * 100)
	pitch = plane.pitch
	bank = plane.roll
	climb = plane.speed * sin(pitch)
	low = clearance < 65
	sink_warning = climb < -20 and clearance < -3 * climb
	night = after_dark
	queue_redraw()

func _draw() -> void:
	if not powered:
		draw_rect(Rect2(Vector2.ZERO, size), INK)
		return
	light = MINT if night else Color("e6f5f7")
	rim = Color("416477") if night else Color("a99f89")
	origin = Vector2(size.x * 0.5, size.y)
	zoom = size.x / 1024.0
	compass()
	attitude()
	dial(Vector2(-240, -106), "SPEED", "KT", speed_kt, 700.0)
	dial(Vector2(240, -106), "ALT", "FT", altitude_ft, 20000.0)
	auxiliary()

func local_frame(center := Vector2.ZERO, angle := 0.0) -> void:
	draw_set_transform(origin + center * zoom, angle, Vector2.ONE * zoom)

func label(at: Vector2, text: String, px: int, color: Color) -> void:
	at.x -= face.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x * 0.5
	draw_string(face, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, color)

func compass() -> void:
	local_frame(Vector2(0, -235))
	draw_rect(Rect2(-111, -22, 222, 47), INK)
	for offset in range(-25, 26):
		var value := wrapi(heading + offset, 0, 360)
		var p := Vector2(offset*4, -17)
		var major := value % 5 == 0
		draw_line(p, p + Vector2(0, 10 if major else 5), light, 2 if major else 1)
		if value%10==0 and abs(offset) <= 23 and abs(offset) >= 13:
			label(p + Vector2(0, 32), "%03d" % value, 13, light)
	draw_rect(Rect2(-35, -22, 70, 47), Color("10252b"))
	label(Vector2(0, 11), "%03d°" % heading, 26, light)
	draw_colored_polygon([Vector2(-6,-22), Vector2(6,-22), Vector2(0,-15)], AMBER)

func bezel(radius: float) -> void:
	draw_circle(Vector2.DOWN * 4, radius + 14, INK)
	draw_circle(Vector2.ZERO, radius + 14, Color("17212a"))
	draw_arc(Vector2.ZERO, radius + 13, PI, TAU, 56, rim, 2, true)
	draw_circle(Vector2.ZERO, radius + 9, INK)
	draw_circle(Vector2.ZERO, radius + 5, LIP)
	draw_circle(Vector2.ZERO, radius + 3, INK)

func glass(radius: float) -> void:
	# A broad, translucent reflection across the curved face.
	var points := PackedVector2Array()
	var colors := PackedColorArray()
	for i in 37:
		var n := Vector2.from_angle(lerpf(3.2, 6.12, i/36.0))
		points.append(n * radius)
		colors.append(Color(0.57, 0.84, 1, -n.y * (0.10 if night else 0.19)))
	draw_polygon(points, colors)
	draw_arc(Vector2.ZERO, radius-2, 3.66, 4.2, 15, Color(0.8, 0.94, 1, 0.25), 2, true)

func attitude() -> void:
	var center := Vector2(0, -107)
	local_frame(center)
	const R := 82.0
	bezel(R)
	local_frame(center, bank)
	# Clip the earth to a chord of the glass. Pitch moves the chord; bank
	# rotates the scale and the horizon together behind the fixed wings.
	var horizon := clampf(pitch * 83, -R + 0.1, R - 0.1)
	var start := asin(horizon / R)
	var ground := PackedVector2Array()
	for i in 65:
		ground.append(Vector2.from_angle(lerpf(start, PI-start, i/64.0)) * R)
	draw_circle(Vector2.ZERO, R, Color("165367") if night else Color("267da5"))
	draw_colored_polygon(ground, Color("563a30") if night else Color("935633"))
	draw_line(ground[0], ground[-1], light, 2, true)
	for i in range(-6, 7):
		var y := horizon + i * 14.5
		if i == 0 or absf(y) > 61:
			continue
		var length := 25 if i % 2 == 0 else 12
		draw_line(Vector2(-length, y), Vector2(length, y), light, 1.5, true)
		if length == 25 and absf(y) < 52:
			label(Vector2(-39, y+4), str(-i*10), 11, light)
	local_frame(center)
	for i in range(-6, 7):
		var n := Vector2.UP.rotated(deg_to_rad(i * 10))
		draw_line(n * 80, n * (68 if i%3==0 else 74), light, 2, true)
	var up := Vector2.UP.rotated(bank)
	var across := up.orthogonal()
	draw_colored_polygon([up*69, up*58 + across*6, up*58 - across*6], AMBER)
	for side in [-1, 1]:
		var wing := [Vector2(56*side, 0), Vector2(20*side, 0), Vector2(20*side, 11)]
		draw_polyline(wing, INK, 8, true)
		draw_polyline(wing, AMBER, 4, true)
	draw_circle(Vector2.ZERO, 6, INK)
	draw_circle(Vector2.ZERO, 4, AMBER)
	glass(R)

func dial(center: Vector2, title: String, unit: String, reading: int, limit: float) -> void:
	local_frame(center)
	if digital:
		var sky := Color("78d0ff")
		draw_rect(Rect2(-88,-81,176,162), Color("0d2233"))
		label(Vector2(0,-47), title, 18, sky)
		label(Vector2(0,0), str(reading), 39, light)
		label(Vector2(0,28), unit, 16, sky)
		for i in 20:
			var full := reading / limit > i / 20.0
			draw_rect(Rect2(-79+i*8,46,6,17), sky if full else LIP)
		if unit == "FT":
			var y := -tanh(climb / 45.0) * 31
			draw_line(Vector2(75,-35), Vector2(75,35), LIP, 3)
			draw_colored_polygon([Vector2(76,y),Vector2(66,y-6),Vector2(66,y+6)], MINT)
		return
	bezel(78)
	var start := deg_to_rad(135)
	var end := deg_to_rad(405)
	var angle := lerpf(start, end, clampf(reading / limit, 0, 1))
	draw_arc(Vector2.ZERO, 73, start, end, 76, LIP, 6, true)
	draw_arc(Vector2.ZERO, 72, start, angle, 76, Color(0.3,1,0.8,0.15), 14, true)
	draw_arc(Vector2.ZERO, 73, start, angle, 76, MINT, 6, true)
	for i in 41:
		var n := Vector2.from_angle(lerpf(start, end, i / 40.0))
		var major := i % 5 == 0
		draw_line(n * 67, n * (57 if major else 63), light, 2 if major else 1, true)
	var v := Vector2.from_angle(angle)
	var wing := v.orthogonal() * 6
	draw_colored_polygon([v * 53, v * 80 + wing, v * 80 - wing], AMBER)
	label(Vector2(0,-24), title, 14, MINT)
	label(Vector2(0,13), str(reading), 32, light)
	label(Vector2(0,44), unit, 14, MINT)
	if unit == "FT":
		# Compress steep climbs rather than pinning the index at the stop.
		var marker := Vector2(49, -tanh(climb / 45.0) * 25)
		draw_line(Vector2(50,-26), Vector2(50,26), LIP, 3, true)
		for i in range(-2,3):
			var p := Vector2(50, i * 12)
			draw_line(p, p + Vector2(5 if i == 0 else 3, 0), light, 1, true)
		draw_colored_polygon([marker, marker + Vector2(-6,-4), marker + Vector2(-6,4)], MINT)
	draw_arc(Vector2.ZERO, 69, 1.15, 2.0, 24, LIP, 3, true)
	glass(78)

func display_at(x: float) -> void:
	local_frame(Vector2(x,-74))
	draw_rect(Rect2(-72,-57,144,119), rim.darkened(0.53))
	draw_rect(Rect2(-72,-57,144,116), INK)
	draw_rect(Rect2(-69,-54,138,112), LIP)
	draw_rect(Rect2(-67,-52,134,108), INK)
	var reflection := Color(0.48,0.69,0.83,0.13)
	draw_polygon([Vector2(-67,-52), Vector2(67,-52), Vector2(67,-21), Vector2(-67,18)],
		[reflection, reflection, Color.TRANSPARENT, Color.TRANSPARENT])

func auxiliary() -> void:
	display_at(-430)
	if avionics.radar:
		radar_scope()
	else:
		label(Vector2(-20,-10), "RADAR", 15, light)
		label(Vector2(-20,10), "STBY", 15, AMBER)
	local_frame(Vector2(-430, -74))
	label(Vector2(43, -36), "%d km" % avionics.km, 12, light)
	lamp(-24, "ARM", avionics.armed, AMBER)
	lamp(-5, "LOW", low, AMBER)
	lamp(14, "SINK", sink_warning, Color("ff665a"))
	label(Vector2(-28, 50), "THR %d%%" % power, 14, MINT)
	draw_rect(Rect2(15, 39, 47, 10), LIP)
	draw_rect(Rect2(15, 39, .47 * power, 10), MINT)
	display_at(430)
	if deck_status:
		label(Vector2(0, 50), deck_status, 16, MINT)
	else:
		label(Vector2(0, 50), "AGL %d FT" % clearance_ft, 15, AMBER if low else MINT)

func lamp(y: int, title: String, on: bool, tint: Color) -> void:
	var window := Rect2(22, y - 6, 42, 16)
	if on:
		draw_rect(window.grow(3), Color(tint, .22))
	draw_rect(window, tint if on else Color("1c3038"))
	label(Vector2(43, y + 6), title, 12, INK if on else Color("71929b"))

func radar_scope() -> void:
	local_frame(Vector2(-451, -83))
	var radius := avionics.RADIUS
	const LINE := Color("329678")
	draw_circle(Vector2.ZERO, radius + 2, Color("05291f"))
	for i in 8:
		var ray := Vector2.from_angle(i * PI / 4)
		draw_line(ray * (0 if i % 2 == 0 else radius - 4), ray * radius, LINE, 1, true)
	for ring in [radius * .5, radius]:
		draw_arc(Vector2.ZERO, ring, 0, TAU, 48, LINE, 1.4, true)
	var beam := Vector2.UP.rotated(avionics.sweep) * radius
	for i in 10:
		draw_colored_polygon([Vector2.ZERO, beam.rotated(-i * .08), beam.rotated(-(i + 1) * .08)],
			Color(MINT, .33 - .032 * i))
	draw_line(Vector2.ZERO, beam, MINT, 1.5, true)
	draw_colored_polygon([Vector2(0, -4), Vector2(3, 3), Vector2(-3, 3)], Color.WHITE)
	for point in avionics.traffic:
		draw_circle(point, 5, Color(MINT, .23))
		draw_circle(point, 2.8, MINT)
	for point in avionics.escorts:
		# Formation spacing is subpixel at this scale. Separate symbols
		# along their true bearings so neither hides behind ownship.
		var p := point.normalized() * maxf(9, point.length())
		draw_colored_polygon([p + Vector2.UP * 4, p + Vector2(4, 3), p + Vector2(-4, 3)],
			avionics.CYAN)
	for point: Vector2 in avionics.targets.values():
		draw_colored_polygon([point + Vector2.UP * 3, point + Vector2.RIGHT * 3,
			point + Vector2.DOWN * 3, point + Vector2.LEFT * 3], AMBER)
	if avionics.selected >= 0:
		draw_arc(avionics.targets[avionics.selected], 6, 0, TAU, 20, Color.WHITE, 2, true)
