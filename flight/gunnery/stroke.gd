extends RefCounted
## Vector lettering and lines for the combat HUD, batched by colour. Every glyph lives
## on a grid 4 wide and 6 high; a pair of digits is one point and ";" lifts the pen.
const GLYPHS := {
	"A": "06 02 20 42 46;04 44", "B": "00 30 41 42 33 03;33 44 45 36 06 00", "C": "41 30 10 01 05 16 36 45",
	"D": "00 30 41 45 36 06 00", "E": "40 00 06 46;03 33", "F": "40 00 06;03 33", "G": "41 30 10 01 05 16 36 45 43 23",
	"H": "00 06;40 46;03 43", "I": "10 30;20 26;16 36", "J": "40 45 36 16 05", "K": "00 06;40 03 46", "L": "00 06 46",
	"M": "06 00 23 40 46", "N": "06 00 46 40", "O": "10 30 41 45 36 16 05 01 10", "P": "06 00 30 41 42 33 03",
	"Q": "10 30 41 45 36 16 05 01 10;24 46", "R": "06 00 30 41 42 33 03;23 46", "S": "41 30 10 01 02 13 33 44 45 36 16 05",
	"T": "00 40;20 26", "U": "00 05 16 36 45 40", "V": "00 26 40", "W": "00 16 23 36 40", "X": "00 46;40 06",
	"Y": "00 23 40;23 26", "Z": "00 40 06 46",
	"0": "00 40 46 06 00", "1": "11 20 26;16 36", "2": "00 40 43 03 06 46", "3": "00 40 46 06;13 43", "4": "00 03 43;40 46",
	"5": "40 00 03 43 46 06", "6": "40 00 06 46 43 03", "7": "00 40 16", "8": "00 40 46 06 00;03 43", "9": "46 40 00 03 43",
	"-": "03 43", "+": "13 33;22 24", ".": "25 26", ":": "21 22;24 25", "/": "06 40", "%": "06 40;00 10 11 01 00;35 45 46 36 35",
	"*": "21 25;02 44;42 04", ">": "01 43 05", "<": "41 03 45", "∞": "23 12 03 14 23 32 43 34 23", "'": "20 21", "(": "30 11 15 36", ")": "10 31 35 16",
	# Cyrillic, for the Su-35 and the MiG-29.
	"А": "06 02 20 42 46;04 44", "Б": "40 00 06 36 45 44 33 03", "В": "00 30 41 42 33 03;33 44 45 36 06 00", "Г": "40 00 06",
	"Д": "06 05 45 46;15 20 40 45", "Е": "40 00 06 46;03 33", "Ж": "00 23 40;06 23 46;20 26", "З": "01 10 30 41 42 33 44 45 36 16 05;13 33",
	"И": "00 06 40 46", "К": "00 06;40 03 46", "Л": "06 16 20 40 46", "М": "06 00 23 40 46", "Н": "00 06;40 46;03 43",
	"О": "10 30 41 45 36 16 05 01 10", "П": "06 00 40 46", "Р": "06 00 30 41 42 33 03", "С": "41 30 10 01 05 16 36 45", "Т": "00 40;20 26",
	"У": "00 23;40 06", "Х": "00 46;40 06", "Ц": "00 05 45 40;45 46", "Ш": "00 06 46 40;20 26", "Ь": "00 06 36 45 44 33 03",
	"Э": "01 10 30 41 45 36 16 05;13 43", "Я": "46 40 10 01 02 13 43;23 06",
	"Й": "00 06 40 46;10 30", "Ф": "20 26;10 30 41 43 34 14 03 01 10", "Ч": "00 03 43;40 46", "Щ": "00 05 45 40;20 25;45 46",
	"Ы": "00 06 26 35 34 23 03;40 46", "Ю": "00 06;03 13;20 30 41 45 36 26 15 11 20", "Ъ": "00 10 16 36 45 44 33 13",
}
const SHADOW := Color(0, .03, .02, .42)
const ADVANCE := 5.7 # Grid units from one letter to the next.

static var _shapes := {}
var _lines := PackedVector2Array()


static func _shape(letter: String) -> PackedVector2Array:
	if _shapes.has(letter):
		return _shapes[letter]
	var pairs := PackedVector2Array()
	for run: String in GLYPHS.get(letter, "").split(";", false):
		var last := Vector2.INF
		for point in run.split(" ", false):
			var next := Vector2(int(point[0]), int(point[1]))
			if last != Vector2.INF:
				pairs.append(last)
				pairs.append(next)
			last = next
	_shapes[letter] = pairs
	return pairs


static func width(text: String, height: float) -> float:
	return maxf(0, text.length() * ADVANCE - (ADVANCE - 4)) * height / 6


## align: 0 starts at p, .5 centres on it, 1 ends there. p.y is the baseline.
func text(p: Vector2, words: String, height: float, align := 0.0) -> void:
	var unit := height / 6
	p.x -= width(words, height) * align
	p.y -= height
	for i in words.length():
		for point in _shape(words[i]):
			_lines.append(p + point * unit)
		p.x += ADVANCE * unit


func line(a: Vector2, b: Vector2) -> void:
	_lines.append(a)
	_lines.append(b)


func path(points: PackedVector2Array, closed := false) -> void:
	for i in points.size() - 1:
		line(points[i], points[i + 1])
	if closed:
		line(points[-1], points[0])


func box(rect: Rect2) -> void:
	path([rect.position, Vector2(rect.end.x, rect.position.y), rect.end, Vector2(rect.position.x, rect.end.y)], true)


func arc(centre: Vector2, radius: float, from := 0.0, to := TAU, steps := 48) -> void:
	var points := PackedVector2Array()
	for i in steps + 1:
		points.append(centre + Vector2.from_angle(lerpf(from, to, float(i) / steps)) * radius)
	path(points)


## Draw what was gathered with a soft edge and a halo, like light on glass.
func flush(canvas: CanvasItem, ink: Color, scale: float, thickness := 1.6) -> void:
	if _lines.is_empty():
		return
	canvas.draw_multiline(_lines, Color(SHADOW, SHADOW.a * ink.a), (thickness + 1.7) * scale)
	canvas.draw_multiline(_lines, Color(ink, .16 * ink.a), (thickness + 2.4) * scale)
	canvas.draw_multiline(_lines, ink, thickness * scale, true)
	_lines.clear()
