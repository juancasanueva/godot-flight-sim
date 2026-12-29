extends Control
## The row along the top of the F-35's display: engine, fuel, weapons, the jet, its alerts, radios and
## the time. A touch on one of BOXES opens its page in the chosen window; SWAP exchanges both halves.
const Signs := preload("res://flight/cockpit/lightning_pages/signs.gd")
const Advice := preload("res://flight/cockpit/lightning_pages/advice.gd")
const Picture := preload("res://flight/cockpit/viper_picture.gd")
const Systems := preload("res://flight/cockpit/lightning_systems.gd")
const TALL := 112.0
## What takes a touch, with its place from the left, pixels.
const BOXES := {"ENG": Vector2(60, 196), "FUEL": Vector2(200, 326), "SMS": Vector2(332, 486), "FCS": Vector2(490, 580), "ICAWS": Vector2(600, 1010),
	"SWAP": Vector2(1100, 1220), "MENU": Vector2(1660, 1764)}

var see: Picture
var powered := false
var _pen := Signs.Stroke.new()


func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE


static func box(title: String) -> Rect2:
	var span: Vector2 = BOXES[title]
	return Rect2(span.x, 0, span.y - span.x, TALL)


func _text(at: Vector2, words: String, height: float, align := 0.0) -> void:
	_pen.text(at, words, height, align)


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Signs.NIGHT if powered else Color.BLACK)
	if not powered:
		return
	var jet: Systems = see.systems
	for x: float in [18.0, size.x - 34]: # The colours of the glass, to check it.
		for i in 3:
			_text(Vector2(x, 38 + i * 26), "RGB"[i], 13)
			_pen.flush(self, [Signs.RED, Signs.LIME, Color("3a62ff")][i], 1, 2.6)
	Signs.gauge(self, _pen, Vector2(136, 60), 36, "", str(roundi(jet.thrust)), jet.thrust / Systems.WET)
	_fuel(jet)
	_weapons()
	Signs.planform(_pen, Vector2(535, 58), 48)
	_pen.flush(self, Signs.LIME if jet.condition >= 1 else (Signs.YELLOW if jet.condition > .45 else Signs.RED), 1, 2)
	_alerts()
	for i in 2:
		_text(Vector2(1052, 46 + i * 36), ["AP", "AT"][i], 20, .5)
	_pen.flush(self, Signs.GREY, 1, 3)
	for side: int in [-1, 1]:
		_pen.path([Vector2(1160 + side * 10, 18), Vector2(1160 + side * 54, 56), Vector2(1160 + side * 10, 94)], true)
	_text(Vector2(1160, 64), "SWAP", 15, .5)
	_pen.flush(self, Signs.AQUA, 1, 2.6)
	_radios()
	_menu_key()
	_data(jet)


func _fuel(jet: Systems) -> void:
	var rows := [["G", Systems.thousands(jet.weight()), Signs.PALE], ["T", Systems.thousands(jet.fuel), Signs.PURPLE], ["I", Systems.thousands(jet.fuel), Signs.PURPLE], ["E", "0.0", Signs.PURPLE]]
	for i in 4:
		_text(Vector2(206, 30 + i * 25), rows[i][0], 15)
		_text(Vector2(276, 30 + i * 25), rows[i][1], 15, 1)
		_pen.flush(self, rows[i][2], 1, 2.7)
	# The level, with the marks of joker and bingo.
	var bar := Rect2(286, 16, 34, 84)
	var share := jet.fuel / Systems.INTERNAL
	draw_rect(Rect2(bar.position.x, bar.end.y - bar.size.y * share, bar.size.x, bar.size.y * share), Signs.PURPLE)
	for mark in [[Systems.JOKER, Signs.PALE], [Systems.BINGO_FUEL, Signs.YELLOW]]:
		var y: float = bar.end.y - bar.size.y * mark[0] / Systems.INTERNAL
		draw_line(Vector2(bar.position.x, y), Vector2(bar.end.x, y), mark[1], 3)


func _weapons() -> void:
	var titles := {"AIM120": "MRM", "AIM9X": "SRM", "GUN": "GUN", "AGM65": "AGM"}
	var row := 0
	for code: String in titles:
		for item in see.weapons:
			if Picture.rack(item.code) == code:
				var count: int = 0 if not item.carried else (item.count if item.count >= 0 else {"GUN": 180, "AGM65": 2}.get(code, 4))
				_text(Vector2(384, 30 + row * 25), str(count), 15, 1)
				_text(Vector2(396, 30 + row * 25), "GBU" if item.code == "GBU24" else titles[code], 15)
				if item.selected:
					_pen.box(Rect2(334, 11 + row * 25, 118, 24))
				_pen.flush(self, Signs.PALE if item.selected else Signs.LIME, 1, 2.7)
				row += 1


func _alerts() -> void:
	var words: String = ["", "LOCK", "MISSILE"][see.warning]
	var tone := Signs.RED
	if not Advice.rows(self, _pen, see, Rect2(606, 8, 200, 98), 4, 13):
		_text(Vector2(706, 66), "ICAWS", 22, .5)
		_pen.flush(self, Signs.AQUA, 1, 3)
	elif words == "":
		var level: int = (see.systems as Systems).messages()[0][1]
		if level < 2:
			words = Advice.LEVELS[level]
			tone = Advice.TONES[level]
	if words and (see.warning < 2 or Signs.flash(see, .36)):
		Signs.block(self, _pen, Rect2(812, 8, 192, 48), words, tone, Signs.NIGHT, 24)


func _radios() -> void:
	var stations := [["A", "V 118.500", "TWR"], ["B", "V 124.850", "COM"], ["C", "U 243.000", "GRD"]]
	for i in 3:
		_text(Vector2(1254, 34 + i * 32), stations[i][0], 15)
		_text(Vector2(1284, 34 + i * 32), stations[i][1], 15)
		_text(Vector2(1420, 34 + i * 32), stations[i][2], 13)
	_text(Vector2(1498, 34), "MISSION", 14)
	var seconds := int(see.now)
	_text(Vector2(1498, 66), "%d:%02d:%02d" % [seconds / 3600, seconds / 60 % 60, seconds % 60], 16)
	_pen.flush(self, Signs.LIME, 1, 2.6)


func _menu_key() -> void:
	var key := Rect2(1670, 12, 84, 88)
	for i in 6:
		_pen.line(key.position + Vector2(i * key.size.x / 5, 0), key.position + Vector2(i * key.size.x / 5, key.size.y))
		_pen.line(key.position + Vector2(0, i * key.size.y / 5), key.position + Vector2(key.size.x, i * key.size.y / 5))
	_pen.flush(self, Signs.GREY, 1, 1.8)
	draw_rect(Rect2(key.position + Vector2(2, 30), Vector2(80, 28)), Signs.NIGHT)
	_text(key.get_center() + Vector2(0, 10), "MENU", 20, .5)
	_pen.flush(self, Signs.AQUA, 1, 3)


func _data(jet: Systems) -> void:
	Signs.legend(_pen, Vector2(1800, 34), ["IFF  MAN", "1 2 3A 4", "00  1200"], 0, 14)
	_pen.flush(self, Signs.PALE, 1, 2.6)
	# The cabin holds the pressure of 8000 feet from there up to 23000.
	var height := maxf(0, see.panel.altitude_ft)
	var cabin := height if height < 8000 else (8000.0 if height < 23000 else 8000 + (height - 23000) * .45)
	Signs.legend(_pen, Vector2(1936, 34), ["29.92", "CAB %05d" % roundi(cabin), "GCAS " + ("PULL UP" if see.panel.sink_warning else "AUTO"), "ALOW 0300"], 0, 13)
	Signs.legend(_pen, Vector2(2082, 34), [Signs.clock(see), "ALPHA %.1f" % jet.alpha, "M %.2f" % jet.mach], 0, 13)
	_pen.flush(self, Signs.LIME, 1, 2.6)
