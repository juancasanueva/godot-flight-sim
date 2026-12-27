extends Control
## One measure of both sides over the days of the war: thin lines, their last values beside
## them, and a cross hair for the hours before. What we only guess of the enemy is a band.
const Look := preload("res://flight/campaign/screen/look.gd")
const War := preload("res://flight/campaign/war.gd")
const LINES := [Color("3d9fd8"), Color("ee6459")] # A step darker than the map: even in lightness, safe for the colour blind.
const HEAD := 62.0
const FOOT := 30.0
const LEFT := 44.0
const RIGHT := 74.0
const GUESS := .12 # Half the band, as a share.

var title := ""
var key := ""
var rows: Array = [] ## The history of the war.
var share := false ## In per cent.
var guessed := true ## The enemy's numbers are the staff's estimate.
var _over := -1


func _init(words := "", field := "", percent := false, estimate := true) -> void:
	title = words
	key = field
	share = percent
	guessed = estimate
	mouse_filter = MOUSE_FILTER_STOP
	mouse_exited.connect(func():
		_over = -1
		queue_redraw())
	resized.connect(queue_redraw)


func take(history: Array) -> void:
	rows = history
	queue_redraw()


func _value(i: int, side: int) -> float:
	var out: float = rows[i][key + str(side)] * (100.0 if share else 1.0)
	return snappedf(out, 5) if side == 1 and guessed else out


func _words(value: float, side: int) -> String:
	return ("~" if side == 1 and guessed else "") + str(roundi(value)) + ("%" if share else "")


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Look.PANEL)
	Look.write(self, Vector2(14, 26), title, 20, Look.WHITE, Look.BOLD)
	var x := 14.0
	for side in 2:
		var name_: String = ["Ours", "Theirs, estimated" if guessed else "Theirs"][side]
		draw_line(Vector2(x, 44), Vector2(x + 16, 44), LINES[side], 2)
		Look.write(self, Vector2(x + 22, 50), name_, 17, Look.MUTED)
		x += 40 + Look.wide(name_, 17)
	if rows.is_empty():
		return
	var plot := Rect2(LEFT, HEAD, size.x - LEFT - RIGHT, size.y - HEAD - FOOT)
	var most := 1.0
	for i in rows.size():
		most = maxf(most, maxf(_value(i, 0), _value(i, 1) * (1 + GUESS if guessed else 1.0)))
	var step := _step(most)
	var top := ceilf(most / step) * step
	var end := maxf(rows[-1].time, 6 * 3600.0)
	for k in int(top / step) + 1:
		var y := plot.end.y - plot.size.y * k * step / top
		draw_line(Vector2(plot.position.x, y), Vector2(plot.end.x, y), Color(Look.LINE, .9 if k else 1.0), 1)
		Look.write(self, Vector2(0, y + 5), str(int(k * step)), 15, Look.MUTED, Look.MONO, LEFT - 8, Look.RIGHT)
	_hours(plot, end)
	var place := func(i: int, value: float) -> Vector2:
		return Vector2(plot.position.x + plot.size.x * rows[i].time / end, plot.end.y - plot.size.y * value / top)
	var ends := []
	for side in [1, 0]:
		var points := PackedVector2Array()
		# More hours than there is room for: the middle of every few.
		var skip := maxi(1, ceili(rows.size() * 3.0 / maxf(1, plot.size.x)))
		for i in range(0, rows.size() - 1, skip):
			var few := range(i, mini(i + skip, rows.size()))
			points.append(place.call(i, few.reduce(func(sum, k): return sum + _value(k, side), 0.0) / few.size()))
		points.append(place.call(rows.size() - 1, _value(rows.size() - 1, side)))
		if side == 1 and guessed and rows.size() > 1:
			for i in points.size() - 1:
				var a := points[i]
				var b := points[i + 1]
				if b.x - a.x < .1:
					continue
				var ha := (plot.end.y - a.y) * GUESS
				var hb := (plot.end.y - b.y) * GUESS
				draw_colored_polygon(PackedVector2Array([a - Vector2(0, ha), b - Vector2(0, hb), b + Vector2(0, hb), a + Vector2(0, ha)]), Color(Look.RED, .14))
		if rows.size() > 1:
			draw_polyline(points, LINES[side], 2, true)
		draw_circle(points[-1], 6, Look.PANEL, true, -1, true)
		draw_circle(points[-1], 4, LINES[side], true, -1, true)
		ends.append([points[-1].y, _words(_value(rows.size() - 1, side), side), points[-1].x])
	# The two last values never stand upon each other.
	if absf(ends[0][0] - ends[1][0]) < 20:
		var middle: float = (ends[0][0] + ends[1][0]) * .5
		var upper := 0 if ends[0][0] < ends[1][0] else 1
		ends[upper][0] = middle - 10
		ends[1 - upper][0] = middle + 10
	for row: Array in ends:
		Look.write(self, Vector2(row[2] + 11, row[0] + 6), row[1], 18, Look.WHITE, Look.MONO)
	if _over >= 0 and _over < rows.size():
		_cross(plot, place)


static func _step(most: float) -> float:
	for step: float in [1, 2, 5, 10, 20, 25, 50, 100, 200]:
		if most / step <= 4:
			return step
	return 500.0


func _hours(plot: Rect2, end: float) -> void:
	var step := 3600.0
	for hours: float in [1, 2, 3, 6, 12, 24, 48]:
		step = hours * 3600
		if end / step <= 6:
			break
	# Marks at whole hours of the day.
	var first := ceilf(War.DAWN / step) * step - War.DAWN
	var time := first
	while time <= end:
		var x := plot.position.x + plot.size.x * time / end
		draw_line(Vector2(x, plot.end.y), Vector2(x, plot.end.y + 5), Look.EDGE, 1)
		var words := War.hour(time) if step < 86400 else War.stamp(time).left(6)
		Look.write(self, Vector2(x - 30, plot.end.y + 21), words, 15, Look.MUTED, Look.MONO, 60, Look.MIDDLE)
		time += step


func _cross(plot: Rect2, place: Callable) -> void:
	var here: Vector2 = place.call(_over, _value(_over, 0))
	draw_line(Vector2(here.x, plot.position.y), Vector2(here.x, plot.end.y), Look.EDGE, 1)
	for side in 2:
		var at: Vector2 = place.call(_over, _value(_over, side))
		draw_circle(at, 6, Look.PANEL, true, -1, true)
		draw_circle(at, 4, LINES[side], true, -1, true)
	var box := Rect2(clampf(here.x + 12, plot.position.x, size.x - 176), plot.position.y + 4, 166, 74)
	draw_rect(box, Color(Look.INK, .95))
	draw_rect(box, Look.EDGE, false, 1)
	Look.write(self, box.position + Vector2(10, 20), War.stamp(rows[_over].time), 16, Look.MUTED, Look.MONO)
	for side in 2:
		var y := box.position.y + 42 + side * 22
		draw_line(Vector2(box.position.x + 10, y - 5), Vector2(box.position.x + 22, y - 5), LINES[side], 2)
		Look.write(self, Vector2(box.position.x + 30, y), ["Ours", "Theirs"][side], 17, Look.SOFT)
		Look.write(self, Vector2(box.position.x, y), _words(_value(_over, side), side), 17, Look.WHITE, Look.MONO, box.size.x - 10, Look.RIGHT)


func _gui_input(event: InputEvent) -> void:
	if not event is InputEventMouseMotion or rows.is_empty():
		return
	var end := maxf(rows[-1].time, 6 * 3600.0)
	var time: float = (event.position.x - LEFT) / maxf(1, size.x - LEFT - RIGHT) * end
	var best := 0
	for i in rows.size():
		if absf(rows[i].time - time) < absf(rows[best].time - time):
			best = i
	if best != _over:
		_over = best
		queue_redraw()
