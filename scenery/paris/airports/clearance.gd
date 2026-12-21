extends RefCounted
## Reserve the expanded CDG airside in the existing offline Paris survey.
## Coordinates from © OpenStreetMap contributors (ODbL), openstreetmap.org/copyright.

const Geo := preload("res://scenery/paris/geo.gd")
const Sites := preload("res://scenery/paris/airports/sites.gd")
const Ground := preload("res://scenery/airport/airfield_ground.gd")
const CHART := Sites.CHART

# West, north, east, south in metres in the runway frame. Separate strips
# leave the landside hotels, access roads and logistics district intact.
const AIRSIDE := [
	# North runways, western freight and de-icing pads
	[-2680, -1440, 1640, -920], [-1880, -1810, 1030, -1400],
	[-1920, -970, -960, -750], [-3750, -1190, -2950, -930],
	[-3110, -985, -1910, -475], [-3120, -640, -2700, -90],
	[-4140, -855, -3040, -715], [-4140, -745, -4050, -455],
	# Terminal 1, central tower and Terminal 3
	[-1040, -990, 205, -125], [-180, -160, -130, 45],
	[100, -395, 610, -120], [595, -610, 1140, -355],
	[590, -450, 780, -105],
	# Maintenance and eastern perimeter
	[920, -960, 1050, -675], [400, -1090, 2260, -895],
	[1710, -610, 2370, -170], [2180, -970, 2360, 260],
	[2550, -50, 2750, 60], [3195, 15, 3360, 180], [3630, -720, 3810, -285],
	# Terminal 2 and connecting taxiways
	[35, -175, 235, 350], [110, 290, 400, 1170], [290, 290, 3560, 1390],
	[865, 205, 3550, 390], [3350, 745, 3970, 1120],
	# South runways
	[-265, 1110, 3880, 1440], [-175, 1430, 4310, 1630],
	[3780, 1290, 4310, 1490], [575, 1610, 3710, 2010],
	# Cargo stands and hangars
	[-1520, 1320, -1150, 2150], [-1380, 1130, 360, 1290],
	[-1320, 1250, -965, 1480], [-1360, 890, -340, 1140],
	[-835, 660, -250, 970], [-90, 705, 85, 875],
]


static func apply(city: Node3D) -> void:
	var frame := Transform2D(-0.082, Geo.project(2.55, 49.01))
	var zones: Array[Ground.Zone] = []
	for strip in AIRSIDE:
		var a := Vector2(strip[0], strip[1])
		var b := Vector2(strip[2], strip[3])
		zones.append(Ground.Zone.new(frame * a.lerp(b, 0.5), frame.x, b - a))
	Sites.grade_airside(city._heights.image, zones)
	city.elevation.update(city._heights.image)
	var mask := preload("res://scenery/paris/airports/road_mask.res") as BitMap
	var corner := Geo.project(2.56762, 49.0041) + CHART.position
	preload("res://scenery/airport/mapped_clearance.gd").apply(city, zones, mask, Rect2(corner, CHART.size))
