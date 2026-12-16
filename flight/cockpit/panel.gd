extends Control

## A fictional instrument binnacle. All positions are relative to the bottom
## center of the glass, except for the canopy bows which follow the window edges.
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
var low: bool
var night: bool
var light: Color
var rim: Color
var origin: Vector2
var zoom: float

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	face.base_font = ThemeDB.fallback_font
	face.variation_embolden = 0.8

func update_flight(plane: RefCounted, clearance: float, after_dark: bool) -> void:
	speed_kt = roundi(plane.speed * 1.94384)
	altitude_ft = roundi(plane.position.y * 3.28084)
	clearance_ft = roundi(clearance * 3.28084)
	heading = wrapi(roundi(-rad_to_deg(plane.yaw)), 0, 360)
	power = roundi(plane.throttle * 100)
	pitch = plane.pitch
	bank = plane.roll
	low = clearance < 65
	night = after_dark
	queue_redraw()

func _draw() -> void:
	light = MINT if night else Color("e6f5f7")
	rim = Color("416477") if night else Color("a99f89")
	origin = Vector2(size.x * 0.5, size.y)
	zoom = minf(size.y / 900, size.x / 1210)
	var edge := origin.x / zoom
	for side in [-1, 1]:
		draw_set_transform(origin, 0, Vector2(side, 1) * zoom)
		canopy(edge, size.y / zoom)
		shell(edge)
	local_frame()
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

func bolt(at: Vector2, angle: float) -> void:
	draw_circle(at + Vector2.DOWN, 6, LIP)
	draw_circle(at, 6, INK)
	draw_circle(at, 4, rim.darkened(0.35))
	var slot := Vector2.from_angle(angle) * 3
	draw_line(at - slot, at + slot, INK, 1.8, true)

func canopy(edge: float, height: float) -> void:
	# Two nested bows with a narrow strip of reflected sky on the inner seal.
	var bow := PackedVector2Array()
	for i in 41:
		var angle := i * PI / 80
		bow.append(Vector2(edge - 378 + 386 * sin(angle), -height + 384 - 465 * cos(angle)))
	bow.append(Vector2(edge + 8, -240))
	draw_polyline(bow, Color(0.59, 0.79, 0.92, 0.04), 126, true)
	draw_polyline(bow, Color(0.67, 0.84, 0.92, 0.07), 98, true)
	draw_polyline(bow, INK, 82, true)
	draw_polyline(bow, LIP, 72, true)
	draw_polyline(bow, Color("141f2b"), 66, true)
	draw_polyline(bow, rim, 46, true)
	draw_polyline(bow, INK, 43, true)
	for i in [20, 26, 32, 38]:
		bolt(bow[i] + Vector2.LEFT * 12, i)
	for i in 3:
		var latch := Vector2(edge-15, -346 + i*23)
		draw_rect(Rect2(latch, Vector2(26, 17)), LIP)
		draw_rect(Rect2(latch, Vector2(25, 13)), INK)
		draw_line(latch, latch + Vector2(25, 0), rim, 2)
	# Foreground rails converge on the instrument hood.
	var rail := Vector2(edge + 10, -275)
	var end := Vector2(365, -26)
	draw_colored_polygon([rail, end, Vector2(390, 0), Vector2(edge + 10, 0)], INK)
	draw_line(rail, end, INK, 44, true)
	draw_line(rail, end, rim, 34, true)
	draw_line(rail, end, LIP, 28, true)
	draw_line(rail, end, INK, 11, true)
	for i in 5:
		var p := rail.lerp(end, 0.06 + i * 0.055)
		draw_line(p + Vector2(-4, 17), p + Vector2(4, -17), AMBER, 8, true)
	for i in 3:
		var p := rail.lerp(end, 0.42 + i * 0.12)
		bolt(p, i)
	# Recessed louvers below the rail, in perspective.
	for i in 5:
		var a := rail.lerp(end, 0.03) + Vector2(0, 40 + i * 20)
		var b := rail.lerp(end, 0.38) + Vector2(0, 37 + i * 8)
		draw_line(a, b, Color("1c2630"), 9, true)
		draw_line(a, b, LIP, 2, true)

func shell(edge: float) -> void:
	var crest := [Vector2(0, -285), Vector2(132, -285), Vector2(166, -254),
		Vector2(334, -235), Vector2(378, -188), Vector2(501, -172), Vector2(551, -111),
		Vector2(edge, -53)]
	var front := [Vector2(0, -267), Vector2(111, -267), Vector2(152, -226),
		Vector2(320, -205), Vector2(364, -163), Vector2(488, -145), Vector2(534, -87),
		Vector2(edge, -29)]
	for i in crest.size() - 1:
		var tint := rim.darkened(0.42 if i % 2 == 0 else 0.62)
		draw_polygon([crest[i], crest[i+1], front[i+1], front[i]], [tint, tint, LIP, LIP])
		var bottom := Color("111923")
		draw_polygon([front[i], front[i+1], Vector2(front[i+1].x, 0), Vector2(front[i].x, 0)],
			[LIP, LIP, bottom, bottom])
	draw_polyline(crest, rim, 3, true)
	draw_polyline(front, Color("0d151e"), 13, true)
	draw_polyline(front, Color("222c36"), 6, true)
	for i in 10:
		var p := Vector2(177 + 13*i, -244 + 1.5*i)
		draw_line(p, p + Vector2(-7, 9), INK, 7, true)
	draw_polyline([Vector2(137, -221), Vector2(132, -20), Vector2(118, 0)], INK, 3, true)
	draw_line(Vector2(346, -170), Vector2(350, 0), INK, 4, true)
	for p in [Vector2(115,-233), Vector2(149,-196), Vector2(324,-177),
			Vector2(149,-20), Vector2(324,-20), Vector2(510,-82)]:
		bolt(p, p.x)
	for x in range(546, int(edge)-18, 60):
		var p := Vector2(x, -25)
		draw_circle(p, 22, INK)
		draw_circle(p, 18, LIP)
		draw_arc(p, 17, PI, TAU, 30, rim, 2, true)
		draw_circle(p, 15, Color("18212b"))
		draw_line(p, p + Vector2.from_angle(x) * 12, rim, 4, true)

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
	var horizon := pitch * 83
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
	label(Vector2(0,-25), "THROTTLE", 15, light)
	label(Vector2(0,12), "%d%%" % power, 30, MINT)
	for i in 14:
		draw_rect(Rect2(-55+i*8,24,6,16), MINT if i < roundi(power*0.14) else LIP)
	display_at(430)
	label(Vector2(0,-25), "CLEARANCE", 15, light)
	label(Vector2(0,11), "%d FT" % clearance_ft, 24, AMBER if low else MINT)
	if low:
		draw_rect(Rect2(-61,20,122,28), AMBER)
		label(Vector2(0,39), "LOW ALTITUDE", 14, INK)
	else:
		for i in 3:
			var p := Vector2(-13 + i*11, 42)
			draw_line(p, p + Vector2(10,-17), AMBER, 6, true)
