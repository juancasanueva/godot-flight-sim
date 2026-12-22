extends "res://scenery/nyc/city/survey.gd"
## The water's edge around the Bay: sea, lakes, piers and marina docks.
## Everything else in the tile is left to the city's own survey.

const Bay := preload("res://scenery/sf/geo.gd")
const DECK := 12.0 # Piers wider than this are drawn as ground.

var ground: Callable
## Outlines of still water, with their islands wound the other way.
var basins: Array[PackedVector2Array] = []
## Piers too narrow for the terrain, and docks: [path, width] each.
var jetties: Array[PackedVector2Array] = []
var docks: Array = []
## Signed distance to the nearest lake shore, like the sea's own field.
var ponds := PackedByteArray()


func _init(relief: Callable) -> void:
	super(Bay, [], [], [])
	ground = relief


func _photo(_path: String) -> Image:
	return Image.create_empty(128, 128, false, Image.FORMAT_RGB8)


func _collect(kind: int, path: PackedVector2Array, props: Dictionary) -> void:
	if props.layer == "water" and kind == MVT.POLYGON:
		_water(kind, path, props)
	elif props.layer == "transportation" and props.get("class") == "pier":
		if kind == MVT.POLYGON:
			_pier(path)
		elif path.size() > 1:
			docks.append([path, 2.4 if _length(path) > 45.0 else 1.5])


func _water(_kind: int, path: PackedVector2Array, props: Dictionary) -> void:
	var label: String = props.get("class", "")
	if label == "swimming_pool":
		return
	if label == "ocean" or (label == "river" and _level(path) < UPLAND):
		rivers.append(path)
	else:
		basins.append(path)


# A flooded dry dock is mapped as a basin on the pier or on the open bay.
func _drain() -> void:
	for i in range(basins.size() - 1, -1, -1):
		var outside := 0
		for p in basins[i]:
			var clear := afloat(p)
			for pier in piers + jetties:
				clear = clear or Geometry2D.is_point_in_polygon(p, pier)
			outside += int(clear)
		if outside * 3 > basins[i].size():
			basins.remove_at(i)


func _level(path: PackedVector2Array) -> float:
	var lowest := INF
	for p in path:
		lowest = minf(lowest, ground.call(p.x + tile.origin.x, p.y + tile.origin.y))
	return lowest


func _pier(path: PackedVector2Array) -> void:
	var area := 0.0
	for i in path.size():
		area += (path[i - 1] - path[0]).cross(path[i] - path[0]) * 0.5
	if area < 20.0:
		return
	var width := 2.0 * area / _length(path)
	if width > DECK:
		piers.append(path)
	else:
		jetties.append(path)


static func _length(path: PackedVector2Array) -> float:
	var total := 0.0
	for i in range(1, path.size()):
		total += path[i - 1].distance_to(path[i])
	return total


func _distance_field() -> PackedByteArray:
	var sea := super()
	_drain()
	# Trace the lakes with the same code, without disturbing the coast.
	var held := [rivers, piers, _shorelines]
	rivers = basins
	piers = [] as Array[PackedVector2Array]
	_shorelines = []
	ponds = super()
	rivers = held[0]
	piers = held[1]
	_shorelines = held[2]
	return sea
