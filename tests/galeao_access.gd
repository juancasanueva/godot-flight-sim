extends SceneTree
## Confirm that the terminal approaches belong to a continuous city road network.
const City := preload("res://scenery/rio/terrain/city.gd")
const Sites := preload("res://scenery/rio/airports/sites.gd")
var graph := {}

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	var city := City.new()
	city.fields = Sites.fields()
	root.add_child(city)
	var site: Dictionary = city.fields[0]
	for key: Vector2i in city._survey:
		var offset: Vector2 = city._bounds.position + Vector2(key) * city._side - site.ramp
		if not Rect2(offset, Vector2.ONE * city._side).grow(120).intersects(site.chart):
			continue
		var data: PackedVector2Array = city._survey[key][1]
		var i := 0
		while i < data.size():
			var end := i + 1 + int(data[i].x)
			for j in range(i + 2, end):
				var a := Vector2i((offset + data[j - 1]).round())
				var b := Vector2i((offset + data[j]).round())
				graph.get_or_add(a, []).append(b)
				graph.get_or_add(b, []).append(a)
			i = end
	var disconnected := false
	for approach: Vector2 in [Vector2(686, -174), Vector2(1148, 117)]:
		var point := Vector2i.ZERO
		var d := INF
		for a: Vector2i in graph:
			for b: Vector2i in graph[a]:
				var foot := Geometry2D.get_closest_point_to_segment(approach, Vector2(a), Vector2(b))
				var distance := approach.distance_to(foot)
				if distance < d:
					d = distance
					point = a
		var queue := [point]
		var visited := {point: true}
		var reach := 0.0
		while not queue.is_empty():
			var a: Vector2i = queue.pop_back()
			reach = maxf(reach, Vector2(a).distance_to(approach))
			for b: Vector2i in graph[a]:
				if not visited.has(b):
					visited[b] = true
					queue.append(b)
		print("Approach ", approach, " nearest ", point, " distance ", d, " network: ", visited.size(), " points covering ", reach, " m")
		disconnected = disconnected or d > 2 or reach < 2000
	city.free()
	quit(int(disconnected))
