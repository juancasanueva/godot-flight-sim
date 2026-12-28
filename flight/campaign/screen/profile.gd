extends Control
## The flight from the side: height over the distance flown, and the heights at which the
## known batteries on the way can see it.
const Look := preload("res://flight/campaign/screen/look.gd")
const Facts := preload("res://flight/campaign/screen/facts.gd")
const Grounds := preload("res://flight/campaign/grounds.gd")
const ROCK := Color("46525c")

var way: Array[Dictionary] = []
var threats: Array[Dictionary] = []
var hills := false # Whether there is any ground to speak of.


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	resized.connect(queue_redraw)


func take(route: Array, list: Array[Dictionary]) -> void:
	way = Facts.profile(route)
	threats = list
	hills = Grounds.hilly()
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Look.PANEL)
	Look.write(self, Vector2(16, 26), "Height on the way", 18, Look.MUTED)
	draw_rect(Rect2(150, 16, 12, 12), Color(Look.RED, .3))
	Look.write(self, Vector2(168, 26), "seen by known batteries", 17, Look.MUTED)
	if way.size() < 2:
		return
	var plot := Rect2(84, 40, size.x - 108, size.y - 66)
	var far: float = maxf(1, way[-1].far)
	var top := 1500.0
	for k in 3:
		var feet := k * 2000
		var y := plot.end.y - plot.size.y * feet * Facts.FOOT / top
		draw_line(Vector2(plot.position.x, y), Vector2(plot.end.x, y), Look.LINE, 1)
		Look.write(self, Vector2(0, y + 5), "%d,000 ft" % (feet / 1000) if feet else "0 ft", 15, Look.MUTED, Look.MONO, 72, Look.RIGHT)
	if hills:
		_mountains(plot, far, top)
	for row in threats if not hills else []:
		var from := -1.0
		for i in way.size():
			var inside: bool = way[i].at.distance_squared_to(row.at) < row.reach * row.reach
			if inside and from < 0:
				from = way[i].far
			if from >= 0 and (not inside or i == way.size() - 1):
				var low: float = plot.end.y - plot.size.y * row.floor / top
				draw_rect(Rect2(plot.position.x + plot.size.x * from / far, plot.position.y, plot.size.x * (way[i].far - from) / far, low - plot.position.y),
					Color(Look.RED, .13))
				from = -1.0
	var line := PackedVector2Array()
	for p in way:
		line.append(Vector2(plot.position.x + plot.size.x * p.far / far, plot.end.y - plot.size.y * p.height / top))
	var under := line.duplicate()
	under.append(plot.end)
	under.append(Vector2(plot.position.x, plot.end.y))
	for i in line.size() - 1:
		if line[i + 1].x - line[i].x > .05 and (line[i].y < plot.end.y - .1 or line[i + 1].y < plot.end.y - .1):
			var foot := PackedVector2Array([line[i], line[i + 1], Vector2(line[i + 1].x, plot.end.y + .1), Vector2(line[i].x, plot.end.y + .1)])
			draw_colored_polygon(foot, Color(Look.AMBER, .10))
	draw_polyline(line, Look.AMBER, 2, true)
	var last := -INF
	for i in way.size():
		if way[i].point >= 0:
			draw_circle(line[i], 6, Look.PANEL, true, -1, true)
			draw_circle(line[i], 4, Look.AMBER, true, -1, true)
			if line[i].x - last > 16:
				Look.write(self, Vector2(line[i].x - 20, plot.end.y + 20), str(way[i].point + 1), 16, Look.AMBER, Look.MONO, 40, Look.MIDDLE)
				last = line[i].x


# The ground under the way, and above every piece of it the heights that are seen from somewhere.
func _mountains(plot: Rect2, far: float, top: float) -> void:
	var foot := plot.end.y
	for i in way.size() - 1:
		var x := [plot.position.x + plot.size.x * way[i].far / far, plot.position.x + plot.size.x * way[i + 1].far / far]
		if x[1] - x[0] < .05:
			continue
		var at: Vector2 = way[i].at.lerp(way[i + 1].at, .5)
		var ground := Grounds.ground(at)
		for row in threats:
			if at.distance_squared_to(row.at) < row.reach * row.reach:
				var low := foot - plot.size.y * maxf(ground + row.floor, Grounds.sight(Grounds.eye(row.at), at)) / top
				if low > plot.position.y:
					draw_rect(Rect2(x[0], plot.position.y, x[1] - x[0], low - plot.position.y), Color(Look.RED, .13))
		draw_rect(Rect2(x[0], foot - plot.size.y * ground / top, x[1] - x[0], plot.size.y * ground / top), ROCK)
