extends "res://flight/cockpit/viper_page.gd"
## One window of the Su-35S displays. Unlike the square pages of other jets each has its own
## size, and its legends stand beside the real keys: a click on either does the same.
const Chart := preload("res://flight/cockpit/viper_pages/map.gd")
const Scope := preload("res://flight/cockpit/viper_pages/radar.gd")
const Optic := preload("res://flight/cockpit/flanker_pages/optic.gd")
const RANGE_KEY := 99 # As in station.gd.
const PRESS := 100 # Answers from here to DIRECT are keys that do not turn the page.
const REACH := 74.0 # Pixels beside an edge that belong to its keys.
const YELLOW := Color("ffe14a")
const GRAY := Color("9fb0aa")
const BLUE := Color("4fb4ff")
enum { TOP, RIGHT, BOTTOM, LEFT }

var area := Vector2(512, 512)
var first := Vector2(37, 26) # Pixels to the first key along an edge and down a side,
var step := Vector2(86.3, 88.4) # and from one to the next.
var print := 17.0 # Height of the legends.
var foot := 30.0 # Room of the legends at the bottom.
var _taken: Array[Rect2] = [] # Words that others must not cover.


func _init() -> void:
	alarm_tab = Vector2.ZERO


func _ready() -> void:
	super()
	size = area
	_ink.size = area
	alarm_frame = Rect2(Vector2(4, 32), area - Vector2(8, 36 + foot)) # Inside the legends.
	if not alarm_tab.x:
		alarm_tab = Vector2(area.x * .5, area.y - 62)


## [edge, number of the key, words, answer, lit], for the page as it is.
func legends() -> Array:
	return []


## The answer that brings a page.
func to(other: int) -> int:
	return DIRECT + other


func spot(edge: int, i: int) -> Vector2:
	match edge:
		TOP: return Vector2(first.x + i * step.x, 0)
		BOTTOM: return Vector2(first.x + i * step.x, area.y)
		LEFT: return Vector2(0, first.y + i * step.y)
	return Vector2(area.x, first.y + i * step.y)


## What a click at a pixel asks for; the keys themselves are just outside the window.
func answer(at: Vector2) -> int:
	var best := 1
	var near := INF
	for item in legends():
		var place := spot(item[0], item[1])
		var off := (at - place).abs()
		var across := off.y if item[0] in [TOP, BOTTOM] else off.x
		var along := off.x if item[0] in [TOP, BOTTOM] else off.y
		if across < REACH and along < 46 and along + across * .2 < near:
			near = along + across * .2
			best = item[3]
	return best


## Keys that change what a page shows, numbered from 0.
func press(_key: int) -> void:
	pass


func _tabs(pen: Look.Stroke) -> void:
	for lit: bool in [false, true]:
		for item in legends():
			if item[4] != lit:
				continue
			var at := spot(item[0], item[1])
			var words: String = item[2]
			if item[0] in [TOP, BOTTOM]:
				var wide := Look.Stroke.width(words, print)
				at.x = clampf(at.x, wide * .5 + 8, area.x - wide * .5 - 8)
				at.y = print + 6 if item[0] == TOP else area.y - 7
				pen.text(at, words, print, .5)
				if lit:
					pen.box(Rect2(at + Vector2(-wide * .5 - 6, -print - 5), Vector2(wide + 12, print + 10)))
			else:
				at.x = 14 if item[0] == LEFT else area.x - 14
				var tall := words.length() * (print + 3)
				at.y = clampf(at.y, tall * .5 + 6, area.y - tall * .5 - 6)
				for i in words.length():
					pen.text(at + Vector2(0, -tall * .5 + (i + 1) * (print + 3) - 2), words[i], print, .5)
				if lit:
					pen.box(Rect2(at + Vector2(-11, -tall * .5 - 3), Vector2(22, tall + 6)))
		pen.flush(_ink, Look.GREEN if lit else Color(Look.GREEN, .78), 1, 2.6)


func _self_test(pen: Look.Stroke) -> void:
	if awake >= .35 and awake < .7:
		_ink.draw_rect(Rect2(Vector2.ZERO, area), Color(.35, .8, .55)) # The backlight warms up.
		return
	var fit := minf(area.x / 512, 1.2)
	_ink.draw_set_transform((area - Vector2.ONE * 512 * fit) * .5, 0, Vector2.ONE * fit)
	super(pen)
	_ink.draw_set_transform(Vector2.ZERO)


func _equipment() -> Array:
	return ["Su-35S", "IUS", "BINS", "N035", "OLS-35", "SUV", "SDU"]


## Words that stand in one colour, as most do here.
func say(pen: Look.Stroke, at: Vector2, words: String, height: float, color: Color, align := 0.0, thick := 2.8) -> void:
	pen.text(at, words, height, align)
	pen.flush(_ink, color, 1, thick)


## Whether words still have room; they keep it from then on.
func claim(at: Vector2, words: String, height: float) -> bool:
	var room := Rect2(at - Vector2(2, height), Vector2(Look.Stroke.width(words, height) + 4, height + 3))
	if _taken.any(func(other: Rect2) -> bool: return other.intersects(room)):
		return false
	_taken.append(room)
	return true


## A line of text with a colour for the name and one for the reading.
func field(pen: Look.Stroke, at: Vector2, title: String, value: String, wide: float, height := 18.0, tone := Look.CYAN) -> void:
	say(pen, at, title, height, Look.GREEN)
	say(pen, at + Vector2(wide, 0), value, height, tone, 1)


static func clock(seconds: float) -> String:
	var s := maxi(0, int(seconds))
	return "%02d:%02d:%02d" % [s / 3600 % 24, s / 60 % 60, s % 60]


## Where the jet should go next: a waypoint, or the nearest runway; Vector2.INF without either.
static func goal(see: Picture) -> Vector2:
	if not see.nav.route.is_empty():
		return see.nav.route[0]
	var own := Vector2(see.position.x, see.position.z)
	var home := Vector2.INF
	for strip in see.nav.runways():
		var middle: Vector2 = (strip[0] + strip[1]) * .5
		if home == Vector2.INF or middle.distance_to(own) < home.distance_to(own):
			home = middle
	return home


## Course in degrees and distance in metres to a point.
static func way_to(see: Picture, point: Vector2) -> Vector2:
	var line := point - Vector2(see.position.x, see.position.z)
	return Vector2(Look.degrees(atan2(line.x, -line.y)), line.length())
