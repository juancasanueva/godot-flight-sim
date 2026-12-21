extends "res://scenery/cape/terrain/bake.gd".CapeSurvey
## Bake only. Rio's survey has streets and district outlines but few of the
## houses north and west of the centre, and almost none of the favelas. Fill
## the vacant plots. Their positions are plausible, not surveyed.

const FAVELAS := preload("res://scenery/rio/terrain/favelas.json")
const OUTLINES := preload("res://scenery/rio/landmarks/outlines.json")
const Groves := preload("res://scenery/rio/terrain/groves.gd")
const Sites := preload("res://scenery/rio/landmarks/reserves.gd")
const AVENUES := ["secondary", "primary"]
# Buildings in a favela are packed by lane and stairway, not by street. An odd
# eighth of a metre in their height selects brick and slab in the shader.
const PACK := 8.0
const CROWD := 7000.0
const ROOM := 250000 # Vertices, below what the runtime can extrude.
const STOREY := 2.75
const CROWN := 3 # Plot cells either side of a photographed tree.
# The survey gives five metres to every building of unknown height. These
# districts are tall: centre, radius, lowest and highest plausible roofs.
const UNKNOWN := 5.0
const TALL := [
	[-43.1805, -22.9133, 260.0, 6.0, 14.0], # Lapa, around the aqueduct
	[-43.1862, -22.9708, 1150.0, 26.0, 39.0], [-43.1775, -22.9643, 600.0, 26.0, 39.0], # Copacabana
	[-43.2030, -22.9838, 950.0, 14.0, 38.0], [-43.2235, -22.9838, 850.0, 14.0, 40.0], # Ipanema, Leblon
	[-43.1860, -22.9510, 750.0, 12.0, 36.0], [-43.1765, -22.9335, 850.0, 18.0, 39.0], # Botafogo, Flamengo
	[-43.1785, -22.9060, 1000.0, 14.0, 62.0], [-43.2330, -22.9235, 1100.0, 9.0, 33.0], # Centro, Tijuca
	[-43.1080, -22.9050, 1000.0, 20.0, 42.0], [-43.1190, -22.8960, 600.0, 14.0, 42.0], # Niterói
]

var dem: Dictionary
var photo: Image # Shared by every tile; a copy each would take 60 GB.
var _sheds: Array[PackedVector2Array] = []
var _sand: Array[PackedVector2Array] = []
var _slums: Array[PackedVector2Array] = []
# Heights depend on beaches that may follow the buildings in a tile.
var _unknown := []
var _surveyed := false
var _ground: Image
var _index: Vector2i
var _start: Vector2i


func compile(index: Vector2i, dir: String, zones: Array) -> bool:
	var origin: Vector2 = _geo.BOUNDS.position + Vector2(index) * _side
	for key: String in OUTLINES.data:
		var site: Array = Sites.SITES[int(key)]
		var at: Vector2 = _geo.project(site[0], site[1]) - origin
		if Rect2(Vector2.ZERO, Vector2.ONE * _side).grow(600.0).has_point(at):
			for flat: Array in OUTLINES.data[key]:
				var ring := PackedVector2Array()
				for i in range(0, flat.size(), 2):
					ring.append(at + Vector2(flat[i], flat[i + 1]))
				_campus.append(ring)
	for record: Array in FAVELAS.data:
		var ring := PackedVector2Array()
		var box := Rect2()
		for i in range(0, record[1].size(), 2):
			ring.append(_geo.project(record[1][i], record[1][i + 1]) - origin)
			box = Rect2(ring[0], Vector2.ZERO) if i == 0 else box.expand(ring[-1])
		if box.intersects(Rect2(Vector2.ZERO, Vector2.ONE * _side)):
			_slums.append(ring)
	skyline_from = 30.0
	_index = index
	_ground = dem[index / 4]
	_start = (index % 4) * 64
	return super(index, dir, zones)


func _collect(kind: int, path: PackedVector2Array, props: Dictionary) -> void:
	var label: String = props.get("class", "")
	if props.layer == "water":
		# Rio's lagoons lie at sea level, unlike Cape Town's reservoirs.
		props = props.duplicate()
		props["class"] = "dock"
	elif props.layer == "landuse" and label in ["commercial", "retail", "industrial"]:
		if label == "industrial":
			_sheds.append(path)
		props = props.duplicate()
		props["class"] = "quarter" # Shops and warehouses line these streets.
	elif props.layer == "landcover" and label == "sand":
		_sand.append(path)
		var shore := path.duplicate()
		shore.append(path[0])
		_pave(_taken, shore, 30.0) # Leave the promenade open.
	elif props.layer == "transportation" and kind == MVT.LINE and label in AVENUES and not props.has("brunnel"):
		_streets.append([path, float(MVT.WIDTH.get(label, 4)) * 0.5])
	super(kind, path, props)


# The tramway over the Arcos da Lapa belongs to the model.
func _street(path: PackedVector2Array, props: Dictionary) -> void:
	if props.get("brunnel") == "bridge":
		for outline in _campus:
			var inside := 0
			for p in path:
				inside += int(Geometry2D.is_point_in_polygon(p, outline))
			if inside > 0 and inside >= path.size() - 2:
				return
	super(path, props)


func _footprint(path: PackedVector2Array, props: Dictionary) -> void:
	if float(props.get("render_height", UNKNOWN)) == UNKNOWN:
		if not _surveyed:
			_unknown.append([path, props])
			return
		var center := Vector2.ZERO
		for p in path:
			center += p / path.size()
		var height := _guess(center, absf(_area(path)))
		if height > 0.0:
			props = props.duplicate()
			props["render_height"] = height
	super(path, props)


func _guess(center: Vector2, area: float) -> float:
	var dice := hash(center.round())
	if area < 260.0:
		for ring in _slums:
			if Geometry2D.is_point_in_polygon(center, ring):
				return _stack(dice)
	if area < 130.0:
		return 0.0
	for ring in _sand: # Kiosks and lifeguard posts stay low.
		if Geometry2D.is_point_in_polygon(center, ring):
			return 0.0
		for i in ring.size():
			if Geometry2D.get_closest_point_to_segment(center, ring[i - 1], ring[i]).distance_to(center) < 24.0:
				return 0.0
	for district in TALL:
		var at: Vector2 = _geo.project(district[0], district[1]) - tile.origin
		if at.distance_to(center) < district[2]:
			var share := pow((dice & 1023) / 1023.0, 1.6 if district[4] > 50.0 else 1.0) if area < 2600.0 else 0.0
			# A few town houses and shops survive between the blocks.
			var floors := roundf(lerpf(district[3], district[4], share) / 3.0) if dice >> 10 & 7 else 2.0
			return floors * 3.0 + 1.0
	return 0.0


func _stack(dice: int) -> float:
	return 0.375 + STOREY * [1, 2, 2, 3, 3, 3, 4, 5][dice >> 19 & 7]


func _settle() -> void:
	_surveyed = true
	for building in _unknown:
		_footprint(building[0], building[1])
	var zone := _blank()
	_neighbourhoods(zone)
	for path in _homes:
		_scan(zone, path, 1 if not Geometry2D.is_polygon_clockwise(path) else 0)
	_groves()
	var works := _blank()
	for path in _sheds:
		_scan(works, path, 1 if not Geometry2D.is_polygon_clockwise(path) else 0)
	for i in works.size():
		zone[i] |= works[i]
	cover._visits = 300000
	cover._edges = 24000000
	var slums := _blank()
	_favelas(slums)
	for i in slums.size():
		zone[i] &= 1 - slums[i]
	_houses(zone, works)
	# Mango trees in the yards, from the canopy's own candidates.
	for index in cover._mask.size():
		var p := cover._point(index)
		if cover._mask[index] == Cover.NONE and _taken[_cell(p)] == 0 and hash(index * 31) % 100 < (30 if zone[_cell(p)] else 0):
			cover._mask[index] = Cover.PARK


# Keep the groves in the photograph, whatever the outline says. The canopy's
# mask has the obvious ones; groves.gd adds crowns wherever a pixel is green.
func _groves() -> void:
	for i in cover._mask.size():
		var p := cover._point(i)
		var c := photo.get_pixelv(_index * 256 + Vector2i(p * (256.0 / _side)))
		if cover._mask[i] != Cover.WOOD and not Groves.green(c):
			continue
		var at := Vector2i(p / PITCH)
		for y in range(maxi(0, at.y - CROWN), mini(_wide, at.y + CROWN + 1)):
			for x in range(maxi(0, at.x - CROWN), mini(_wide, at.x + CROWN + 1)):
				_taken[y * _wide + x] = 1


func _blank() -> PackedByteArray:
	var grid := PackedByteArray()
	grid.resize(_taken.size())
	return grid


# The runtime extrudes a district within a fixed vertex budget.
func _room() -> float:
	return (ROOM - (buildings.size() - count) * 5) / 20.0 - 30.0


func _houses(zone: PackedByteArray, works: PackedByteArray) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(tile.cell)
	var length := 0.0
	for street in _streets:
		for i in range(1, street[0].size()):
			length += street[0][i - 1].distance_to(street[0][i])
	# Widen the plots rather than run out of buildings half way.
	var spread := maxf(1.0, length * 2.0 * 0.6 / 12.0 / maxf(1.0, _room()))
	var blocks := _apartments()
	for street in _streets:
		var path: PackedVector2Array = street[0]
		var wide: bool = street[1] > 4.0
		for side: float in [-1.0, 1.0]:
			var along := rng.randf_range(4.0, 12.0)
			for i in range(1, path.size()):
				var span := path[i - 1].distance_to(path[i])
				var axis := path[i - 1].direction_to(path[i])
				var out: Vector2 = axis.orthogonal() * side
				while along < span and _room() > 0.0:
					var at := path[i - 1] + axis * along
					var front := rng.randf_range(7.5, 12.5) * spread
					var depth := rng.randf_range(10.0, 17.0)
					var yard := rng.randf_range(1.5, 4.0)
					var height: float = 3.25 + 3.0 * [0, 0, 1, 1, 1, 2][rng.randi_range(0, 5)]
					var gap := rng.randf_range(0.3, 2.6)
					if works[_cell(at + out * 30.0)] == 1:
						front = rng.randf_range(20.0, 46.0)
						depth = rng.randf_range(24.0, 52.0)
						yard = rng.randf_range(5.0, 9.0)
						height = snappedf(rng.randf_range(6.5, 11.0), 0.25)
						gap = rng.randf_range(6.0, 16.0)
					elif rng.randf() < blocks * (1.9 if wide else 1.0):
						front = rng.randf_range(13.0, 21.0)
						depth = rng.randf_range(15.0, 24.0)
						yard = rng.randf_range(3.0, 6.0)
						# Four floors without a lift, or a tower over parking.
						height = 3.0 * (rng.randi_range(4, 5) if rng.randf() < 0.6 else rng.randi_range(8, 12)) + 1.5
						gap = rng.randf_range(3.0, 7.0)
					var center: Vector2 = at + out * (street[1] + yard + depth * 0.5)
					if _steep(center) < 0.42 and _vacant(center, axis * front * 0.5, out * depth * 0.5, zone) \
							and _build(center, axis * front * 0.5, out * depth * 0.5, height):
						along += front + gap
					else:
						along += 4.0
				along -= span


# The share of apartment blocks among the unmapped plots.
func _apartments() -> float:
	var middle: Vector2 = _geo.lon_lat(tile.origin + Vector2.ONE * _side * 0.5)
	if middle.y < -22.935 and middle.x > -43.25:
		return 0.45 # Botafogo, Copacabana, Ipanema and Leblon.
	if middle.y < -22.96:
		return 0.22 # Barra da Tijuca
	if middle.y < -22.905 and middle.x > -43.27:
		return 0.25 # Tijuca and Vila Isabel
	return 0.16 if middle.x > -43.14 and middle.y < -22.87 else 0.05


func _favelas(slums: PackedByteArray) -> void:
	var bounds := Rect2(Vector2.ZERO, Vector2.ONE * _side)
	for ring in _slums:
		_scan(slums, ring, 1)
	var lanes := FastNoiseLite.new()
	lanes.frequency = 1.0 / 210.0
	# Neighbours may overlap, but keep clear of whatever was mapped.
	var mapped := _taken.duplicate()
	var pack := maxf(PACK, sqrt(slums.count(1) * PITCH * PITCH / CROWD))
	var first := Vector2i((tile.origin / pack).floor())
	var steps := ceili(_side / pack) + 1
	for y in steps:
		for x in steps:
			var grid := first + Vector2i(x, y)
			var dice := hash(grid)
			var jitter := Vector2(dice & 255, (dice >> 8) & 255) / 255.0 - Vector2.ONE * 0.5
			var p := (Vector2(grid) + jitter * 0.34) * pack - tile.origin
			if not bounds.grow(-5.0).has_point(p) or slums[_cell(p)] == 0 or (dice >> 16) % 100 < 9 or _room() < 0.0:
				continue
			var half := Vector2.from_angle(lanes.get_noise_2dv(p + tile.origin) * PI) * (3.0 + 1.3 * (dice >> 24 & 15) / 15.0) * pack / PACK
			var deep := half.orthogonal().normalized() * (3.0 + 1.6 * (dice >> 28 & 7) / 7.0) * pack / PACK
			var free := _steep(p) < 1.05
			for corner: Vector2 in [Vector2.ZERO, half + deep, half - deep, deep - half, -half - deep]:
				free = free and mapped[_cell(p + corner * 0.8)] == 0
			if free:
				_build(p, half, deep, _stack(dice))


func _height(cell: Vector2i) -> float:
	var c := _ground.get_pixelv((_start + cell).clamp(Vector2i.ZERO, Vector2i.ONE * 255))
	return c.r8 * 256.0 + c.g8 + c.b8 / 256.0


func _steep(p: Vector2) -> float:
	var c := Vector2i(p / _grid)
	return Vector2(_height(c + Vector2i.RIGHT) - _height(c + Vector2i.LEFT),
			_height(c + Vector2i.DOWN) - _height(c + Vector2i.UP)).length() / (2.0 * _grid)
