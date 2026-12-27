extends Control
## After a sortie: how it ended, what it was worth, what happened when, the logbook, and
## what the war has done meanwhile, beside the map as it stands now.
const Look := preload("res://flight/campaign/screen/look.gd")
const Facts := preload("res://flight/campaign/screen/facts.gd")
const Map := preload("res://flight/campaign/screen/map.gd")
const War := preload("res://flight/campaign/war.gd")
const GRADES := ["Failed", "Fair", "Good", "Outstanding"]
const LINE := 34.0

signal left

var report := {}
var war: War
var map := Map.new()
var onward := Look.button("Back to the war", "Primary")
var _news: Array[Dictionary] = []


func _init() -> void:
	map.margins = Vector4(20, 40, 20, 40)
	add_child(map)
	add_child(onward)
	onward.pressed.connect(func(): left.emit())
	resized.connect(_layout)


func open(new_war: War, new: Dictionary) -> void:
	war = new_war
	report = new
	_news.clear()
	map.visible = war != null
	if war:
		map.show_war(war)
		var log: Array = report.get("log", [])
		_news = Facts.news(war, log[0].time if log else war.clock - 1800)
	_layout()


func _room() -> float:
	return clampf(size.x * .6, 900, 1180)


func _layout() -> void:
	var wide := _room()
	onward.position = Vector2(28, size.y - 66)
	onward.size = Vector2(220, 46)
	map.position = Vector2(wide, 0)
	map.size = Vector2(size.x - wide, size.y)
	map.whole(true)
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Look.PANEL)
	var room := _room()
	draw_line(Vector2(room - .5, 0), Vector2(room - .5, size.y), Look.LINE)
	var x := 28.0
	var wide := room - 56
	var grade := clampi(report.get("grade", 0), 0, 3)
	var color := Look.RED if grade == 0 else Look.AMBER
	draw_rect(Rect2(x, 44, 44, 3), color)
	Look.write(self, Vector2(x, 98), report.get("outcome", "Debriefing"), 46, Look.WHITE, Look.BOLD, wide - 260)
	Look.write(self, Vector2(x, 128), Facts.listing([report.get("flight", ""), report.get("task", "")].filter(func(w): return w != "")), 22, Look.AMBER, Look.TEXT, wide - 260)
	for k in 4:
		draw_rect(Rect2(x + wide - 229 + k * 59, 70, 52, 9), color if k <= grade else Look.LINE)
	Look.write(self, Vector2(x + wide - 240, 110), GRADES[grade], 28, color, Look.BOLD, 240, Look.RIGHT)
	draw_line(Vector2(x, 150.5), Vector2(x + wide, 150.5), Look.LINE)
	var half := (wide - 40) * .5
	var middle := maxf(500, size.y * .54)
	_results(Vector2(x, 184), half, middle)
	_log(Vector2(x + half + 40, 184), half, "As it happened", report.get("log", []), middle, true)
	draw_line(Vector2(x, middle + .5), Vector2(x + wide, middle + .5), Look.LINE)
	if war:
		logbook(self, Vector2(x, middle + 32), half, war)
		_log(Vector2(x + half + 40, middle + 32), half, "Meanwhile in the war", _news, size.y - 30, false)


func _results(at: Vector2, wide: float, end: float) -> void:
	Look.write(self, at, "This sortie", 18, Look.MUTED)
	var y := at.y + LINE
	var note: String = report.get("note", "")
	var low := end - 20 - (Look.tall(note, wide, 20) + 8 if note else 0.0)
	for row: Array in report.get("rows", []):
		if y > low:
			break
		_pair(self, Vector2(at.x, y), wide, row[0], str(row[1]))
		y += LINE
	if note:
		Look.lines(self, Vector2(at.x, y + 6), note, wide, 20, Look.AMBER)


# Hours and words on a line of time; of too many the last ones.
func _log(at: Vector2, wide: float, title: String, list: Array, end: float, amber: bool) -> void:
	Look.write(self, at, title, 18, Look.MUTED)
	var y := at.y + LINE
	var fits := int((end - y - 6) / 29)
	var some := list.slice(-fits)
	if some.is_empty():
		Look.write(self, Vector2(at.x, y), "Nothing to report.", 19, Look.FAINT)
	if some.size() > 1:
		draw_line(Vector2(at.x + 60, y - 6), Vector2(at.x + 60, y - 6 + 29 * (some.size() - 1)), Look.LINE, 1.5)
	for row: Dictionary in some:
		Look.write(self, Vector2(at.x, y), War.hour(row.time), 17, Look.MUTED, Look.MONO)
		var color: Color = Look.AMBER if amber else [Look.RED, Look.FAINT, Look.BLUE][row.good + 1]
		draw_circle(Vector2(at.x + 60, y - 6), 4, color, true, -1, true)
		Look.write(self, Vector2(at.x + 76, y), row.text, 19, Look.WHITE if amber else Look.SOFT, Look.TEXT, wide - 76)
		y += 29


static func _pair(on: CanvasItem, at: Vector2, wide: float, words: String, value: String) -> void:
	Look.write(on, at, words, 20, Look.SOFT, Look.TEXT, wide - 100)
	Look.write(on, at + Vector2(wide - 120, 0), value, 20, Look.WHITE, Look.MONO, 120, Look.RIGHT)
	on.draw_line(at + Vector2(0, 11.5), at + Vector2(wide, 11.5), Color(Look.LINE, .7))


## The pilot's numbers of the whole war.
static func logbook(on: CanvasItem, at: Vector2, wide: float, of: War) -> void:
	Look.write(on, at, "Your logbook", 18, Look.MUTED)
	var pilot: Dictionary = of.pilot
	var y := at.y + LINE
	for row in [["Sorties", str(pilot.sorties)], ["Hours flown", "%d:%02d" % [int(pilot.seconds) / 3600, int(pilot.seconds) / 60 % 60]], ["Aircraft shot down", str(pilot.air)],
			["Targets on the ground", str(pilot.ground)], ["Landings", str(pilot.landings)], ["Aircraft lost", str(pilot.lost)], ["Score", str(pilot.score)]]:
		_pair(on, Vector2(at.x, y), wide, row[0], row[1])
		y += LINE
