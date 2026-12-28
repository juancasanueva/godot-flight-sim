extends SceneTree
## Looks over the real ground of a theatre for places to stand on: dry, level and clear
## of buildings, bridges and runways. Writes theatres/<city>.dat, which the war and the
## sortie use.
##     godot --headless --path . -s flight/campaign/survey/survey.gd -- bay|york|cape [places|lanes|roofs|hills]
## With the last word only that part is done again.
const Theatre := preload("res://flight/campaign/theatre.gd")
const Land := preload("res://flight/campaign/survey/land.gd")
const Grounds := preload("res://flight/campaign/grounds.gd")
const CITIES := {
	"bay": ["res://flight.tscn", "res://flight/campaign/survey/bay.gd"],
	"york": ["res://flight/destinations/new_york.tscn", "res://flight/campaign/survey/regional.gd"],
	"cape": ["res://flight/destinations/cape.tscn", "res://flight/campaign/survey/cape.gd"],
}
const PACE := 20.0 # Metres between the points a column drives along.
## Metres around the middle that have to be free and level.
const ROOM := {"Shelter": 24.0, "Hangar": 29.0, "FuelTank": 20.0, "Bunker": 16.0, "Tower": 9.0, "SiteRadar": 15.0, "Command": 17.0,
	"Tents": 25.0, "Depot": 24.0, "Power": 20.0}
const HILLS := 250.0 # Side of the squares that know how high the ground is,
const LOOK := 25.0 # and metres between the points that are looked at.
const APRON := 34.0 # Metres from a shelter to the jets in front of it.
var game: Node
var land: Land
var rng := RandomNumberGenerator.new()
var strips := []
var ramps := []


func _initialize() -> void:
	var asked := OS.get_cmdline_user_args()
	survey.call_deferred(asked[0], asked[1] if asked.size() > 1 else "")


func survey(city: String, part: String) -> void:
	Theatre.use(city)
	game = load(CITIES[city][0]).instantiate()
	root.add_child(game)
	await process_frame
	land = load(CITIES[city][1]).new(game)
	if city == "bay":
		for strip in Theatre.plan.strips("KSFO"):
			strips.append([strip[0], strip[1], 60.0])
	for site in game.regional_fields:
		for strip in site.strips:
			strips.append([strip[0], strip[1], strip[2] * .5 + absf(strip[5])])
		ramps.append([site.ramp, maxf(site.size.x, site.size.y) * .5])
	land.open()
	var out: Dictionary = FileAccess.open(Theatre.plan.grounds, FileAccess.READ).get_var() if part else {}
	if part in ["", "places"]:
		out.places = _places()
	if part in ["", "lanes"]:
		out.lanes = _lanes()
	if part in ["", "roofs"]:
		var roofs := land.roofs()
		if roofs:
			out.roofs = roofs
	if part in ["", "hills"] and Theatre.plan.mountains:
		out.hills = _hills()
	var file := FileAccess.open(Theatre.plan.grounds, FileAccess.WRITE)
	file.store_var(out)
	print("%d kB" % (file.get_length() / 1024))
	file.close()
	quit()


func _places() -> Array:
	rng.seed = 20260621
	var out := []
	for i in Theatre.PLACES.size():
		out.append(_place(i))
		print(Theatre.PLACES[i].title, "   works ", out[i].works.size(), "   posts ", out[i].posts.size(), "   batteries ", out[i].batteries.size())
	return out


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
	if land.built(p, room, middle):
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


func _seek(middle: Vector2, near: float, far: float, room: float, taken: Array, tries := 1400, slope := .12, felled := false) -> Vector2:
	for n in tries:
		var p := middle + Vector2.from_angle(rng.randf() * TAU) * sqrt(rng.randf_range(near * near, far * far) * (.15 + .85 * n / tries))
		if p.distance_to(middle) < near or not _off_strips(p, room):
			continue
		if ramps.any(func(r): return r[0].distance_to(p) < r[1] * .75):
			continue
		if taken.any(func(t): return t[0].distance_to(p) < t[1] + room):
			continue
		if _free(p, room, slope) and (felled or land.clear(p, room)):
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
		own = Theatre.plan.strips(plan.code)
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
			var turn := rng.randi_range(0, 7) * PI / 4
			if airfield:
				turn = _bearing(own[0][1] - own[0][0]) + (PI / 2 if rng.randf() < .5 else -PI / 2)
			for far in [700.0, 900.0, 1100.0, 1400.0, 1700.0, 2100.0, 2600.0]:
				at = _seek(middle, 0, far, room, taken, 900, .12 if far < 2000 else .25)
				if not at.is_finite():
					continue
				if row[0] != "Shelter":
					break
				# Two jets stand in front of the doors.
				var ways := [0, PI, PI / 2, -PI / 2].filter(func(way: float) -> bool: return _apron(at, turn + way, taken))
				if ways:
					turn += ways[0]
					taken.append([at - Vector2(sin(turn), cos(turn)) * APRON, 18.0])
					break
				taken.pop_back()
				at = Vector2.INF
			if not at.is_finite():
				push_warning("No room for %s at %s" % [row[0], plan.title])
				at = middle
			works.append(Vector3(at.x, at.y, turn))
	var batteries := []
	for n in 6:
		var at := _seek(middle, 250, 1500, 38, taken, 900, .16)
		if not at.is_finite():
			at = _seek(middle, 100, 2600, 30, taken, 1500, .25)
		if not at.is_finite(): # In the woods they cut a clearing.
			at = _seek(middle, 100, 3200, 30, taken, 1500, .25, true)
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


func _apron(door: Vector2, turn: float, taken: Array) -> bool:
	var p := door - Vector2(sin(turn), cos(turn)) * APRON
	return _off_strips(p, 0) and _free(p, 17) and land.clear(p, 17, false) \
		and not taken.slice(0, -1).any(func(t: Array) -> bool: return t[0].distance_to(p) < t[1] + 17)


# The front of a model is -z.
func _bearing(way: Vector2) -> float:
	return atan2(-way.x, -way.y)


## The way every column takes, a point every 20 metres; water and what is built are left out.
func _lanes() -> Dictionary:
	var out := {}
	for i in Theatre.PLACES.size():
		for id in Theatre.PLACES[i].ways:
			var j := Theatre.index(id)
			if j < i:
				continue
			var line := land.way(i, j)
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
					if _free(spot, 5, .5) and land.passable(spot) and _off_strips(spot, -40):
						break
					spot = p + Vector2.from_angle(n * 2.4) * (4 + n * 1.4)
				var good := _free(spot, 5, .5)
				dry += int(good)
				# A point with no ground under it keeps its place in the row.
				points.append(Vector3(spot.x, spot.y, _bearing(ahead)) if good else Vector3(p.x, p.y, INF))
			out[Vector2i(i, j)] = points
			print("%s to %s: %d points, %d on dry ground" % [Theatre.PLACES[i].title, Theatre.PLACES[j].title, steps, dry])
	return out


## The highest and the usual ground in every square of the board. See grounds.gd.
func _hills() -> Dictionary:
	var size := Vector2i((Theatre.BOUNDS.size / HILLS).ceil())
	var high := PackedByteArray()
	var mean := PackedByteArray()
	var looks := int(HILLS / LOOK)
	for y in size.y:
		for x in size.x:
			var top := 0.0
			var sum := 0.0
			for k in looks * looks:
				var p := Theatre.BOUNDS.position + Vector2(x, y) * HILLS + Vector2(k % looks + .5, k / looks + .5) * LOOK
				var h := maxf(0, _height(p))
				top = maxf(top, h)
				sum += h
			high.append(mini(255, ceili(top / Grounds.STEP)))
			mean.append(mini(255, roundi(sum / looks / looks / Grounds.STEP)))
	return {"side": HILLS, "wide": size.x, "high": high, "mean": mean}
