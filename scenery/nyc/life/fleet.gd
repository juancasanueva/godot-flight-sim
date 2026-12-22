extends "res://scenery/nyc/harbor.gd"
## New York's own boats: the orange Staten Island ferries, commuter catamarans
## on the East River and the Hudson, yellow water taxis, freight and sail.
## The first ten also appear in the water's reflections.

const Shore := preload("res://scenery/nyc/city/shore.gd")
const Kit := preload("res://scenery/paris/life/kit.gd")
const Course := preload("res://scenery/paris/harbor.gd").RiverRoute
const Boats := preload("res://models/nyc/life.glb")
# Whitehall to St George, west of Governors Island.
const STATEN := [[-74.0160, 40.6978], [-74.0262, 40.6890], [-74.0385, 40.6755],
	[-74.0550, 40.6570], [-74.0672, 40.6462]]
# Under the three bridges and up to Long Island City.
const EAST := [[-74.0035, 40.7030], [-73.9968, 40.7053], [-73.9900, 40.7067], [-73.9830, 40.7072],
	[-73.9760, 40.7090], [-73.9718, 40.7135], [-73.9690, 40.7200], [-73.9665, 40.7280],
	[-73.9660, 40.7360], [-73.9645, 40.7430]]


func _shore(bay: Node3D) -> void:
	super(bay)
	ocean.set_shader_parameter("havens", Shore.havens())


func _populate_fleet() -> void:
	var boats := Boats.instantiate()
	var hulls := {}
	for part in ["StatenIslandFerry", "RiverFerry", "WaterTaxi"]:
		hulls[part] = Kit.repaint((boats.get_node(part) as MeshInstance3D).mesh)
	boats.free()
	var ships := preload("res://models/freighters.glb").instantiate()
	var lanes := _lanes()
	_launch("Cargo_1", ships.get_node("MarinStar").mesh, lanes[0], freight)
	_launch("Cargo_2", ships.get_node("PointReyes").mesh, lanes[1], freight)
	ships.free()
	for i in 3:
		_launch("Staten_%d" % (i + 1), hulls.StatenIslandFerry, Course.new(STATEN, (i + 0.12) / 3.0, 8.0, Geo, 70.0))
	for i in 3:
		_launch("Ferry_%d" % (i + 1), hulls.RiverFerry, Course.new(EAST, (i + 0.30) / 3.0, 12.0, Geo, 45.0))
	for i in 2:
		_launch("Hudson_%d" % (i + 1), hulls.RiverFerry, lanes[2 + i])
	for i in 2:
		_launch("Taxi_%d" % (i + 1), hulls.WaterTaxi, lanes[4 + i])
	var yachts := preload("res://scenery/life/models.gd")
	for i in 4:
		var sail := yachts.new().cutter([Color.CORAL, Color.DEEP_SKY_BLUE, Color.GOLD, Color.RED][i])
		_launch("Sail_%d" % (i + 1), sail, lanes[6 + i])
