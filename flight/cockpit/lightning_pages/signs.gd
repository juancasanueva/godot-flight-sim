extends "res://flight/cockpit/viper_pages/map.gd"
## Colours, outlines and small symbols of the F-35's large display. What a finger can use is cyan, data
## are green, the jet's outline is white, fuel is purple, and grey words stand for what is not in use.
const Systems := preload("res://flight/cockpit/lightning_systems.gd")
const Shapes := preload("res://flight/cockpit/raptor_pages/signs.gd")
const Rose := preload("res://flight/cockpit/strike_pages/rose.gd")
const NIGHT := Color("05080a") # The empty glass.
const LIME := Color("2cf23c")
const AQUA := Color("1fe0ea")
const PURPLE := Color("cf52f2")
const PALE := Color("e9eeee")
const GREY := Color("858c8f")
const RULE := Color("6d7578") # Lines between the windows.
const YELLOW := Color("f6ec1e")
const SKY := Color("2f7fc9")
const EARTH := Color("55403c")
const DART := Shapes.DART
const TOP := 58.0 # Pixels that the title takes.
## Half of the jet seen from above, nose up, in units of half its length: body, wing with its two moving
## edges, tailplane and fin.
const BODY := [Vector2(0, -1), Vector2(.05, -.88), Vector2(.09, -.72), Vector2(.115, -.60), Vector2(.17, -.55), Vector2(.21, -.40), Vector2(.225, -.17),
	Vector2(.66, .13), Vector2(.68, .16), Vector2(.68, .25), Vector2(.66, .27), Vector2(.30, .35), Vector2(.27, .44), Vector2(.47, .60), Vector2(.485, .64),
	Vector2(.485, .73), Vector2(.24, .84), Vector2(.18, .73), Vector2(.10, .70), Vector2(.08, .78), Vector2(0, .80)]
const FRONT_EDGE := [Vector2(.25, -.06), Vector2(.645, .20)]
const FLAPERON := [Vector2(.30, .225), Vector2(.585, .165), Vector2(.595, .27), Vector2(.31, .345)]
const FIN := [Vector2(.185, .20), Vector2(.215, .17), Vector2(.265, .30), Vector2(.255, .48), Vector2(.21, .56), Vector2(.17, .42)]
const PLAIN := [Vector2(0, -1), Vector2(.10, -.62), Vector2(.2, -.45), Vector2(.22, -.17), Vector2(.68, .14), Vector2(.68, .26), Vector2(.3, .35), Vector2(.48, .62),
	Vector2(.48, .73), Vector2(.2, .8), Vector2(0, .74)]
## The jet from its left side, nose at the left, in units of half its length.
const SIDE := [Vector2(-1, .035), Vector2(-.90, -.015), Vector2(-.76, -.05), Vector2(-.66, -.125), Vector2(-.57, -.15), Vector2(-.46, -.135), Vector2(-.30, -.10),
	Vector2(.10, -.095), Vector2(.52, -.085), Vector2(.60, -.10), Vector2(.80, -.335), Vector2(.945, -.33), Vector2(.86, -.085), Vector2(.84, -.045), Vector2(.98, -.03), Vector2(.98, -.015),
	Vector2(.84, .005), Vector2(.84, .05), Vector2(.74, .085), Vector2(.30, .125), Vector2(-.25, .125), Vector2(-.62, .085), Vector2(-.82, .06)]
const HOOD := [Vector2(-.76, -.05), Vector2(-.55, -.055), Vector2(-.46, -.135)]
const BOW := [Vector2(-.655, -.125), Vector2(-.615, -.055)]


## Points of a half, or of the other half when `side` is -1.
static func half(points: Array, at: Vector2, size: float, side := 1) -> PackedVector2Array:
	var line := PackedVector2Array()
	for point: Vector2 in points:
		line.append(at + point * Vector2(side, 1) * size)
	return line


## The jet from above with the lines of its wings, its fins and its tail.
static func planform(pen: Stroke, at: Vector2, size: float, detail := true) -> void:
	for side: int in [-1, 1]:
		pen.path(half(BODY, at, size, side))
		if detail:
			pen.path(half(FRONT_EDGE, at, size, side))
			pen.path(half(FLAPERON, at, size, side), true)
			pen.path(half(FIN, at, size, side), true)
			pen.path(half([Vector2(.115, -.60), Vector2(.12, -.44), Vector2(.21, -.40)], at, size, side))


## A legend that a finger can use, or one that is not in use; `lines` stand below each other.
static func legend(pen: Stroke, at: Vector2, lines: Array, align := 0.0, height := 15.0) -> void:
	for i in lines.size():
		pen.text(at + Vector2(0, i * (height + 7)), lines[i], height, align)


## The name of a page and the mode of the jet at the upper left.
static func title(on: Control, pen: Stroke, see: Picture, words: String) -> void:
	legend(pen, Vector2(14, 28), [words, mode(see)], 0, 16)
	pen.flush(on, LIME, 1, 2.8)


static func mode(see: Picture) -> String:
	if not see.nav.armed or see.weapon == "":
		return "NAV"
	return "AS1" if see.weapon.begins_with("AGM") else "AA1"


## The words for the weapon that the trigger would send.
static func weapon(see: Picture) -> String:
	for item in see.weapons:
		if item.selected:
			if not item.carried or item.count == 0:
				return item.name + " EMPTY"
			return "%s %s" % [item.name, "SHOOT" if see.shoot else ("RDY" if see.nav.armed else "SAFE")]
	return "NO WPN SELECTED"


## A dial open at the upper left, where its reading stands. Its hand turns clockwise from there; the
## part beyond `red` is not allowed.
static func gauge(on: Control, pen: Stroke, at: Vector2, radius: float, words: String, value: String, share: float, red := INF) -> void:
	const FROM := -PI * .5
	const SPAN := PI * 1.5
	var tone := RED if share > red else LIME
	pen.arc(at, radius, FROM, FROM + SPAN, 44)
	for i in 4:
		var way := Vector2.from_angle(FROM + SPAN * i / 3)
		pen.line(at + way * radius, at + way * (radius + 7))
	var hand := Vector2.from_angle(FROM + SPAN * clampf(share, 0, 1.04))
	var tip := at + hand * (radius - 5)
	pen.line(at, tip)
	pen.path([tip - hand.rotated(.42) * 13, tip, tip - hand.rotated(-.42) * 13])
	pen.flush(on, tone, 1, 2.8)
	if red < INF:
		on.draw_arc(at, radius + 3.5, FROM + SPAN * red, FROM + SPAN, 16, RED, 3.4, true)
	pen.text(at + Vector2(-radius * .16, -radius * .72), value, radius * .46, 1)
	pen.flush(on, tone, 1, 3.1)
	if words:
		pen.text(at + Vector2(0, radius + radius * .66), words, radius * .42, .5)
		pen.flush(on, LIME, 1, 2.9)


## Figures around a point, ten to a turn, and a short hand outside the reading.
static func dots(on: Control, pen: Stroke, at: Vector2, radius: float, share: float, words: String, tone: Color, height := 18.0) -> void:
	for i in 10:
		on.draw_circle(at + Vector2.UP.rotated(i * TAU / 10) * radius, radius * .075, tone, true, -1, true)
	var way := Vector2.UP.rotated(share * TAU)
	pen.line(at + way * radius * .58, at + way * radius * .9)
	pen.flush(on, tone, 1, 4.2)
	pen.text(at + Vector2(0, height * .5), words, height, .5)
	pen.flush(on, tone, 1, 2.9)


## Black and yellow stripes around a key that must not be touched by mistake.
static func danger(on: Control, pen: Stroke, box: Rect2, lines: Array) -> void:
	const WIDE := 9.0
	on.draw_rect(box, YELLOW)
	var x := box.position.x - box.size.y
	while x < box.end.x:
		var stripe := PackedVector2Array([Vector2(x, box.end.y), Vector2(x + 9, box.end.y), Vector2(x + 9 + box.size.y, box.position.y), Vector2(x + box.size.y, box.position.y)])
		for part in Geometry2D.intersect_polygons(stripe, corners(box)):
			on.draw_colored_polygon(part, Color.BLACK)
		x += 21
	on.draw_rect(box.grow(-WIDE), NIGHT)
	for i in lines.size():
		pen.text(box.get_center() + Vector2(0, (i - (lines.size() - 1) * .5) * 21 + 7), lines[i], 14, .5)
	pen.flush(on, AQUA, 1, 2.7)


static func corners(box: Rect2) -> PackedVector2Array:
	return PackedVector2Array([box.position, Vector2(box.end.x, box.position.y), box.end, Vector2(box.position.x, box.end.y)])


## The part of a line inside a box, or nothing.
static func inside(pen: Stroke, a: Vector2, b: Vector2, box: PackedVector2Array) -> void:
	for part in Geometry2D.intersect_polyline_with_polygon(PackedVector2Array([a, b]), box):
		pen.path(part)


## Words in a filled block.
static func block(on: Control, pen: Stroke, box: Rect2, words: String, fill: Color, tone: Color, height: float, align := .5) -> void:
	on.draw_rect(box, fill)
	pen.text(Vector2(box.position.x + 8 if align == 0 else box.get_center().x, box.get_center().y + height * .5), words, height, align)
	pen.flush(on, tone, 1, 3)


static func flash(see: Picture, period := .5) -> bool:
	return Shapes.flash(see, period)


static func clock(see: Picture) -> String:
	return "%02d:%02d:%02dZ" % [int(see.hour), int(see.hour * 60) % 60, int(see.hour * 3600) % 60]


static func ground_speed(see: Picture) -> int:
	return roundi(see.speed * Vector2(see.path.x, see.path.z).length() * 1.94384)
