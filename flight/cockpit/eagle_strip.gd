extends Control
## The boxes along the top of the F-15EX's large display, and the list of cautions that
## opens below them. Each box shows a system; those of eagle_displays.gd TAPS take taps.
const Look := preload("res://flight/cockpit/viper_pages/look.gd")
const Picture := preload("res://flight/cockpit/viper_picture.gd")
const Rose := preload("res://flight/cockpit/strike_pages/rose.gd")
const Systems := preload("res://flight/cockpit/eagle_systems.gd")
const TITLES := ["TIME", "CAUTION", "A/P", "R1", "R2", "HF", "IFF", "EGI", "LAW", "TCN", "ILS", "HUD", "GCWS", "NF", "POS", "KEY", "SSB"]
const EDGES := [0, 68, 184, 299, 466, 638, 804, 968, 1066, 1161, 1259, 1356, 1456, 1554, 1656, 1769, 1846, 1920] # Pixels.
const STAY := 12.0 # Seconds that the list stays open for a new caution.
const WHITE := Color("eef4ff")
const DIM := Color("8fa0b8")

var see: Picture
var powered := false
var format := 0
var _wish := false # What the pilot asked for, until the next caution.
var _since := -INF # The caution that it was about.
var _pen := Look.Stroke.new()


func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE


## Pixels of a box.
static func box(title: String) -> Rect2:
	var i := TITLES.find(title)
	return Rect2(EDGES[i], 0, EDGES[i + 1] - EDGES[i], 104)


func _lines() -> Array[String]:
	return (see.systems as Systems).advisories()


func cautious() -> bool:
	return not _lines().is_empty()


func _latest() -> float:
	var last := -INF
	for title: String in see.systems.faults:
		if Systems.WORDS.has(title):
			last = maxf(last, see.systems.faults[title])
	return last


## True while the list of cautions is open.
func listed() -> bool:
	if not cautious():
		return false
	var latest := _latest()
	return _wish if _since == latest else see.now - latest < STAY


func toggle() -> void:
	_wish = not listed()
	_since = _latest()


func words(title: String) -> String:
	var panel := see.panel
	var nav := see.nav
	match title:
		"TIME": return "%02d\n%02d\n%02d" % [int(see.hour), int(see.hour * 60) % 60, int(see.hour * 3600) % 60]
		"CAUTION": return ["CAUTION", "LOCK", "MISSILE"][see.warning]
		"A/P": return "A/P\nOFF"
		"R1": return "R1\n118.50"
		"R2": return "R2\nOFF"
		"HF": return "*HF\n02.0000\nHF OFF"
		"IFF": return "IFF ON\nM1-0000\nM3-1200"
		"EGI": return "PP-EGI1\n%03d'" % Look.degrees(see.heading)
		"LAW": return "LAW\n250"
		"TCN":
			var home := Rose.nearest(see)
			return "TCN\nOFF" if home == Vector2.INF else "TCN\n" + Look.range_text(home.distance_to(Vector2(see.position.x, see.position.z)))
		"ILS": return "ILS\n" + ("ON" if see.gear else "OFF")
		"HUD": return "HUD"
		"GCWS": return "PULL\nUP" if panel.sink_warning else "GCWS\nON"
		"NF": return "NF-ON\nTF-" + ("ON" if panel.clearance_ft < 1500 and not see.gear else "OFF")
		"POS": return "POS\nUPDATE"
		"KEY": return "KEY\nPAD"
		"SSB": return "SSB\n%d" % (format + 1)
	return nav.guidance


func _tone(title: String) -> Color:
	match title:
		"CAUTION": return Look.RED if see.warning else (Color("ffd52e") if cautious() else DIM)
		"R1", "EGI": return Look.GREEN
		"LAW": return Look.RED if see.panel.low else WHITE
		"GCWS": return Look.RED if see.panel.sink_warning else Look.GREEN
	return WHITE


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color("050a12") if powered else Color.BLACK)
	if not powered:
		return
	for title: String in TITLES:
		var cell := box(title).grow(-2)
		var tone := _tone(title)
		if title == "CAUTION" and see.warning > 1 and fposmod(see.now, .4) < .24:
			draw_rect(cell, Color(Look.RED, .85))
			tone = WHITE
		draw_rect(cell, tone, false, 3)
		# The corner that marks what can be pressed.
		draw_colored_polygon([cell.end, cell.end - Vector2(13, 0), cell.end - Vector2(0, 13)], tone)
		var lines := words(title).split("\n")
		var tall := 17.0 if lines.size() == 3 else 19.0
		for i in lines.size():
			_pen.text(Vector2(cell.get_center().x, cell.get_center().y + (i - (lines.size() - 1) * .5) * (tall + 11) + tall * .5), lines[i],
				minf(tall, tall * (cell.size.x - 20) / maxf(1, Look.Stroke.width(lines[i], tall))), .5)
		_pen.flush(self, tone, 1, 3)
	draw_line(Vector2(0, 104), Vector2(size.x, 104), WHITE, 2)
	if listed():
		_list()


func _list() -> void:
	var lines := _lines().slice(0, 12)
	var sheet := Rect2(EDGES[1], 106, 500, 20 + ceili(lines.size() / 2.0) * 34)
	draw_rect(sheet, Color("0a0f18"))
	draw_rect(sheet, Color("ffd52e"), false, 3)
	for i in lines.size():
		_pen.text(sheet.position + Vector2(16 + i % 2 * 244, 36 + i / 2 * 34), lines[i], 20)
	_pen.flush(self, Color("ffd52e"), 1, 3.2)
