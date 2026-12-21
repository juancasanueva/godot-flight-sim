extends "res://tests/rio_roads.gd"
## Exercise the same rendered-mesh check on both sides of the Paris survey
## and on the Manhattan street grid, independently of the CPU height sampler.

const NYC := preload("res://scenery/nyc/terrain/city.gd")
const Paris := preload("res://scenery/paris/terrain/city.gd")


func _run() -> void:
	_check_city(NYC.new(), [Vector2(-73.97, 40.758), Vector2(-73.939, 40.85)])
	_check_city(Paris.new(), [Vector2(2.343, 48.886), Vector2(2.335, 48.79)])
	quit(int(failed))


func _check_city(city: NYC, sites: Array) -> void:
	root.add_child(city)
	if city.street != city.facades:
		push_error("Shared city street material was not installed")
		failed = true
	_read_relief(city)
	for site: Vector2 in sites:
		var point: Vector2 = city._geo.project(site.x, site.y)
		var key := Vector2i((point - city._geo.BOUNDS.position) / side)
		var district: NYC.Block = NYC.Block.new(key, city._geo)
		district.build_tile([PackedVector3Array(), city._survey[key][1]], city._heights)
		_check_surface(district.arrays, key)
	city.free()
