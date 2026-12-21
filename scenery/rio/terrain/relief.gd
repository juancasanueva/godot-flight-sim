extends "res://scenery/nyc/terrain/heights.gd"
## Rio's terrain grid with finer insets on the landmark peaks. Trees, stations
## and contact read the same surface that the ground shader draws.

const Rio := preload("res://scenery/rio/geo.gd")
const Peaks := preload("res://scenery/rio/terrain/peaks.gd")

var _areas: Array[Rect2] = []
var _layers: Array[PackedFloat32Array] = []
var _reach: Rect2
var _wide := Peaks.EXTENT.x * Peaks.FINE + 1
var _pitch := Peaks.STEP / Peaks.FINE


func _init(source: Image, insets: Array) -> void:
	super(source.get_data(), [], Rio)
	image = source
	for i in insets.size():
		var area := Rect2(Rio.BOUNDS.position + Vector2(Peaks.INSETS[i]) * step, Vector2(Peaks.EXTENT) * step)
		_reach = area if i == 0 else _reach.merge(area)
		_areas.append(area)
		_layers.append(insets[i].get_data().to_float32_array())


func inset(p: Vector2) -> int:
	if _reach.has_point(p):
		for i in _areas.size():
			if _areas[i].has_point(p):
				return i
	return -1


func coarse(x: float, z: float) -> float:
	return super.sample(x, z)


func sample(x: float, z: float) -> float:
	var p := Vector2(x, z)
	var layer := inset(p)
	if layer < 0:
		return super(x, z)
	var grid := (p - _areas[layer].position) / _pitch
	var i := int(grid.x)
	var j := int(grid.y)
	var f := grid - Vector2(i, j)
	var at := (j * _wide + i) * 2
	var data := _layers[layer]
	return maxf(0.0, lerpf(lerpf(data[at], data[at + 2], f.x),
			lerpf(data[at + _wide * 2], data[at + _wide * 2 + 2], f.x), f.y))
