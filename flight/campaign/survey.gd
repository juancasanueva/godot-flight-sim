extends SceneTree
## Looks over the real ground of the theatre for places to stand on: dry, level and clear
## of buildings, bridges and runways. Writes grounds.dat, which the war and the sortie use.
##     godot --headless --path . -s flight/campaign/survey.gd
const Theatre := preload("res://flight/campaign/theatre.gd")
const Field := preload("res://scenery/airport/field.gd")
const Sites := preload("res://scenery/airport/sites.gd")
const PATH := "res://flight/campaign/grounds.dat"
const SQUARE := 100.0 # Of the grid the columns find their way on,
const PACE := 20.0 # and between the points they drive along.
## Metres around the middle that have to be free and level.
const ROOM := {"Shelter": 17.0, "Hangar": 26.0, "FuelTank": 15.0, "Bunker": 16.0, "Tower": 9.0, "SiteRadar": 15.0, "Command": 17.0,
	"Tents": 18.0, "Depot": 28.0, "Power": 27.0}
var game: Node
var rng := RandomNumberGenerator.new()
var strips := []
var ramps := []


func _initialize() -> void:
	call_deferred("survey")


func survey() -> void:
	game = load("res://flight.tscn").instantiate()
	root.add_child(game)
	await process_frame
	for strip in Field.STRIPS:
		strips.append([strip[0], strip[1], 60.0])
	for site in Sites.FIELDS:
		for strip in site.strips:
			strips.append([strip[0], strip[1], strip[2] * .5 + absf(strip[5])])
		ramps.append([site.ramp, maxf(site.size.x, site.size.y) * .5])
	rng.seed = 20260621
	var out := []
	for i in Theatre.PLACES.size():
		out.append(_place(i))
		print(Theatre.PLACES[i].title, "   works ", out[i].works.size(), "   posts ", out[i].posts.size(), "   batteries ", out[i].batteries.size())
	var lanes := _lanes()
	var file := FileAccess.open(PATH, FileAccess.WRITE)
	file.store_var({"places": out, "lanes": lanes})
	print("%d kB" % (file.get_length() / 1024))
	file.close()
	quit()


func _height(p: Vector2) -> float:
	return game.bay.height_at(p.x, p.y)


## Dry and level over this circle, and nothing built on it.
func _free(p: Vector2, room: float, slope := .12) -> bool:
	if not Theatre.BOUNDS.grow(-150).has_point(p):
		return false
	var middle := _height(p)
	if middle < 1.5:
		return false
	for k in 8:
		var h := _height(p + Vector2.from_angle(k * TAU / 8) * room)
		if h < 1.2 or absf(h - middle) > room * slope + .4:
			return false
	for x in range(floori((p.x - room) / 128), floori((p.x + room) / 128) + 1):
		for y in range(floori((p.y - room) / 128), floori((p.y + room) / 128) + 1):
			for entry in game.obstacles.near(Vector2i(x, y)):
				var box: AABB = entry[0]
				if box.end.y > middle + .5 and Rect2(box.position.x, box.position.z, box.size.x, box.size.z).grow(room).has_point(p):
					return false
	for y in [2.5, 9.0]:
		for k in 4:
			var q := p + Vector2.from_angle(k * TAU / 4) * room * .6
			if game._contact(Vector3(q.x, middle + y, q.y)):
				return false
	return true


func _off_strips(p: Vector2, room: float) -> bool:
	for strip in strips:
		if Geometry2D.get_closest_point_to_segment(p, strip[0], strip[1]).distance_to(p) < strip[2] + room + 24:
			return false
	return true


func _seek(middle: Vector2, near: float, far: float, room: float, taken: Array, tries := 1400, slope := .12) -> Vector2:
	for n in tries:
		var p := middle + Vector2.from_angle(rng.randf() * TAU) * sqrt(rng.randf_range(near * near, far * far) * (.15 + .85 * n / tries))
		if p.distance_to(middle) < near or not _off_strips(p, room):
			continue
		if ramps.any(func(r): return r[0].distance_to(p) < r[1] * .75):
			continue
		if taken.any(func(t): return t[0].distance_to(p) < t[1] + room):
			continue
		if _free(p, room, slope):
			taken.append([p, room])
			return p
	return Vector2.INF


func _place(i: int) -> Dictionary:
	var plan := Theatre.PLACES[i]
	var middle := plan.at
	var works := []
	var taken := []
	var airfield: bool = plan.kind == Theatre.Kind.AIRFIELD
	var own := []
	if airfield:
		own = Field.STRIPS if plan.code == "KSFO" else Sites.FIELDS.filter(func(f): return f.code == plan.code)[0].strips
	var strip := 0
	for row in Theatre.WORKS[plan.kind]:
		for n in row[1]:
			if row[0] == "Runway":
				var s: Array = own[mini(strip, own.size() - 1)]
				# Two halves of the only runway count as two.
				var at: Vector2 = s[0].lerp(s[1], .5 if own.size() > 1 else (.3 + .4 * strip))
				works.append(Vector3(at.x, at.y, _bearing(s[1] - s[0])))
				strip += 1
				continue
			var room: float = ROOM[row[0]]
			var at := Vector2.INF
			for far in [700.0, 1100.0, 1700.0, 2600.0]:
				at = _seek(middle, 0, far, room, taken, 900, .12 if far < 2000 else .25)
				if at.is_finite():
					break
			if not at.is_finite():
				push_warning("No room for %s at %s" % [row[0], plan.title])
				at = middle
			var turn := rng.randi_range(0, 7) * PI / 4
			if airfield:
				turn = _bearing(own[0][1] - own[0][0]) + (PI / 2 if rng.randf() < .5 else -PI / 2)
			works.append(Vector3(at.x, at.y, turn))
	var batteries := []
	for n in 6:
		var at := _seek(middle, 250, 1500, 34, taken, 900, .16)
		if not at.is_finite():
			at = _seek(middle, 100, 2600, 24, taken, 1500, .25)
		if at.is_finite():
			batteries.append(Vector3(at.x, at.y, rng.randf() * TAU))
	# Troops stand together, eight and eight.
	var posts := []
	var groups := []
	for n in 9:
		var core := _seek(middle, 60, 900, 12, groups, 900, .2)
		if not core.is_finite():
			core = _seek(middle, 60, 2200, 12, groups, 900, .3)
		if not core.is_finite():
			continue
		groups[-1][1] = 70.0
		var facing := rng.randf() * TAU
		var near := []
		for k in 8:
			var at := _seek(core, 0, 60 + k * 12, 6, near, 250, .3)
			if at.is_finite():
				near[-1][1] = 8.0
				posts.append(Vector3(at.x, at.y, facing + rng.randf_range(-.5, .5)))
	return {"works": works, "batteries": batteries, "posts": posts}


# The front of a model is -z.
func _bearing(way: Vector2) -> float:
	return atan2(-way.x, -way.y)


## The way every column takes, a point every 20 metres; water and what is built are left out.
func _lanes() -> Dictionary:
	var size := Vector2i((Theatre.BOUNDS.size / SQUARE).floor())
	var grid := AStarGrid2D.new()
	grid.region = Rect2i(Vector2i.ZERO, size)
	grid.update()
	for y in size.y:
		for x in size.x:
			var p := Theatre.BOUNDS.position + (Vector2(x, y) + Vector2(.5, .5)) * SQUARE
			var h := _height(p)
			var steep := maxf(absf(_height(p + Vector2(50, 0)) - h), absf(_height(p + Vector2(0, 50)) - h))
			grid.set_point_weight_scale(Vector2i(x, y), 45.0 if h < 1.2 else 1 + steep * .25)
	var out := {}
	for i in Theatre.PLACES.size():
		for id in Theatre.PLACES[i].ways:
			var j := Theatre.index(id)
			if j < i:
				continue
			var cells := grid.get_id_path(_cell(Theatre.PLACES[i].at, size), _cell(Theatre.PLACES[j].at, size))
			var way := Curve2D.new()
			for k in range(0, cells.size(), 3):
				way.add_point(Theatre.BOUNDS.position + (Vector2(cells[k]) + Vector2(.5, .5)) * SQUARE)
			way.add_point(Theatre.PLACES[j].at)
			var line := way.tessellate()
			for turn in 3:
				for k in range(1, line.size() - 1):
					line[k] = (line[k - 1] + line[k] * 2 + line[k + 1]) / 4
			var points := PackedVector3Array()
			var walked := Curve2D.new()
			for p in line:
				walked.add_point(p)
			var steps := maxi(2, int(walked.get_baked_length() / PACE))
			var dry := 0
			for k in steps:
				var p := walked.sample_baked(k * PACE)
				var ahead := walked.sample_baked(k * PACE + 8) - walked.sample_baked(maxf(0, k * PACE - 8))
				var spot := p
				for n in 40:
					if _free(spot, 5, .5) and _off_strips(spot, -40):
						break
					spot = p + Vector2.from_angle(n * 2.4) * (4 + n * 1.4)
				var good := _free(spot, 5, .5)
				dry += int(good)
				# A point with no ground under it keeps its place in the row.
				points.append(Vector3(spot.x, spot.y, _bearing(ahead)) if good else Vector3(p.x, p.y, INF))
			out[Vector2i(i, j)] = points
			print("%s to %s: %d points, %d on dry ground" % [Theatre.PLACES[i].title, Theatre.PLACES[j].title, steps, dry])
	return out


func _cell(at: Vector2, size: Vector2i) -> Vector2i:
	return Vector2i(((at - Theatre.BOUNDS.position) / SQUARE).floor()).clamp(Vector2i.ZERO, size - Vector2i.ONE)
