extends RefCounted
## Where the landmark kits stand, and the ground they keep clear of surveyed
## buildings: longitude, latitude, heading in degrees from east towards south,
## then the reach to the west, east, north and south of the model's own frame.
## Bake the survey again after changing a plot.

const Geo := preload("res://scenery/sf/geo.gd")

const SITES := {
	"SalesforceTower": [-122.396928, 37.789774, 45.0, -27, 27, -27, 27],
	"TransitCenter": [-122.39688, 37.789116, -44.9, -213, 213, -24, 24],
	"Transamerica": [-122.402785, 37.795167, -9.0, -27, 48, -27, 27],
	"California555": [-122.403725, 37.792113, -8.7, -48, 48, -34, 30],
	"Fremont181": [-122.395309, 37.789765, 45.0, -19, 19, -21, 21],
	"MillenniumTower": [-122.396191, 37.790416, 45.0, -24, 62, -18, 18],
	"Embarcadero1": [-122.399623, 37.794484, -8.5, -42, 42, -22, 22],
	"Embarcadero2": [-122.398513, 37.794991, -9.3, -42, 42, -22, 22],
	"Embarcadero3": [-122.397353, 37.795124, -8.9, -42, 42, -22, 22],
	"Embarcadero4": [-122.396199, 37.7953, -9.1, -40, 40, -22, 22],
	"HyattRegency": [-122.395691, 37.794297, -9.0, -58, 58, -40, 40],
	"California345": [-122.400457, 37.792588, -8.7, -42, 42, -21, 21],
	"California101": [-122.398119, 37.792956, -9.1, -41, 41, -40, 40],
	"RinconSouth": [-122.39216, 37.78577, 42.9, -16, 16, -11, 11],
	"RinconNorth": [-122.39204, 37.786428, -45.0, -12, 12, -16, 16],
	"NewMontgomery140": [-122.400029, 37.786622, 45.0, -24, 24, -22, 22],
	"Marriott": [-122.404402, 37.78526, 45.7, -54, 54, -36, 36],
	"SFMOMA": [-122.400591, 37.785798, -44.8, -42, 28, -50, 50],
	"RussBuilding": [-122.402877, 37.791402, -9.1, -23, 23, -41, 41],
	"MarkHopkins": [-122.410237, 37.791469, -8.6, -30, 30, -31, 31],
	"Fairmont": [-122.410331, 37.792411, -9.0, -38, 64, -43, 43],
	"FerryBuilding": [-122.393471, 37.795515, -36.3, -28, 28, -102, 102],
	"ChaseCenter": [-122.387832, 37.767884, 0.0, -84, 72, -98, 98],
	"OraclePark": [-122.38961, 37.77833, 0.0, -72, 142, -124, 108],
	"CoitTower": [-122.405835, 37.802374, -14.6, -12, 12, -12, 12],
	"CityHall": [-122.419257, 37.779273, -9.2, -53, 53, -66, 66],
	"OperaHouse": [-122.420936, 37.778573, -8.7, -52, 52, -37, 37],
	"VeteransBuilding": [-122.421036, 37.779545, -9.2, -43, 43, -35, 35],
	"PalaceOfFineArts": [-122.448404, 37.802919, -8.6, -28, 40, -40, 40],
	"GraceCathedral": [-122.413503, 37.791851, -8.8, -48, 50, -22, 22],
	"StMary": [-122.425386, 37.784236, -9.3, -53, 53, -61, 61],
	"PeterAndPaul": [-122.410272, 37.801589, -9.0, -21, 21, -24, 27],
	"SaintIgnatius": [-122.451918, 37.776498, 80.4, -20, 20, -34, 34],
	"MissionDolores": [-122.426953, 37.764351, -5.3, -30, 28, -17, 18],
	"PaintedLady1": [-122.432711, 37.776065, -9.0, -7, 8, -3, 3],
	"PaintedLady2": [-122.432723, 37.776128, -9.0, -7, 8, -3, 3],
	"PaintedLady3": [-122.432734, 37.776195, -9.0, -7, 8, -3, 3],
	"PaintedLady4": [-122.432746, 37.776261, -9.0, -7, 8, -3, 3],
	"PaintedLady5": [-122.432758, 37.776327, -9.0, -7, 8, -3, 3],
	"PaintedLady6": [-122.432769, 37.776393, -9.0, -7, 8, -3, 3],
	"PaintedLady7": [-122.432781, 37.776459, -9.0, -7, 8, -3, 3],
	"DeYoung": [-122.468679, 37.771497, -42.0, -80, 82, -41, 44],
	"Academy": [-122.466094, 37.769826, -42.0, -84, 84, -55, 55],
	"Conservatory": [-122.460223, 37.772617, -5.6, -38, 38, -18, 30],
	"LegionOfHonor": [-122.500758, 37.784534, -41.1, -48, 48, -32, 32],
	"SutroTower": [-122.452847, 37.755237, 0.0, -32, 32, -32, 32],
	"FortPoint": [-122.477128, 37.810603, -34.3, -56, 56, -30, 30],
	"DutchWindmill": [-122.509403, 37.770441, 0.0, -9, 9, -9, 9],
	"GhirardelliTower": [-122.42224, 37.805314, -9.0, -7, 7, -7, 7],
	"GhirardelliSign": [-122.42314, 37.805647, -9.0],
	"Alcatraz": [-122.423, 37.8267, 40.0, -250, 160, -180, 90],
	"SatherTower": [-122.257833, 37.872061, -15.3, -9, 9, -9, 9],
	"TribuneTower": [-122.270827, 37.803053, 26.6, -15, 15, -17, 17],
	"OaklandCityHall": [-122.272604, 37.805322, 26.6, -25, 25, -29, 29],
	"KaiserCenter": [-122.264077, 37.808822, -31.2, -62, 62, -24, 48],
	"ChristTheLight": [-122.263132, 37.81055, 12.0, -28, 28, -36, 36],
	"Coliseum": [-122.200545, 37.751698, -21.9, -144, 144, -144, 144],
	"OaklandArena": [-122.202929, 37.750279, -24.8, -66, 66, -66, 66],
	"OaklandTemple": [-122.199084, 37.808012, 4.6, -34, 34, -46, 46],
	"Claremont": [-122.242174, 37.859498, -41.8, -44, 44, -82, 82],
	"USSHornet": [-122.302966, 37.772736, 4.0, -138, 138, -24, 30],
	"Balclutha": [-122.42225, 37.8095, 223.0, -40, 54, -8, 8],
	"Eureka": [-122.42177, 37.80975, 43.0, -46, 46, -13, 13],
	"Pampanito": [-122.4164, 37.80996, 40.0, -48, 48, -4, 4],
	"SkyStar": [-122.4140, 37.8084, -9.0, -23, 23, -8, 8],
}
## Ships ride on the tide line, whatever the terrain map says there.
const AFLOAT := ["USSHornet", "Balclutha", "Eureka", "Pampanito"]
## Colonnades and bridges, in the Bay's frame: east, south, radius.
const CIRCLES := [[2600, 1800, 60], [2590, 1960, 60]]
## East, south, heading, then reach as above.
const SPANS := [
	[0, 0, 84.27, -1420, 1720, -52, 24], # Golden Gate
	[7740, 3700, -49.45, 60, 3290, -36, 36], # Bay Bridge, western crossing
	# The survey's own bridge towers, which stand up to 140 m from the modelled ones.
	[-82, -624, 84.27, -34, 34, -34, 34], # Golden Gate, north
	[36, 655, 84.27, -34, 34, -34, 34], # Golden Gate, south
	[10534, 516, -45, -34, 34, -34, 34], # Bay Bridge, east
]


## Metres east and south of the Golden Gate, and the turn of the X axis.
static func frame(name: String) -> Transform2D:
	var site: Array = SITES[name]
	return Transform2D(deg_to_rad(site[2]), Geo.project(site[0], site[1]))


static func plots() -> Array[PackedVector2Array]:
	var result: Array[PackedVector2Array] = []
	for circle in CIRCLES:
		var ring := PackedVector2Array()
		for i in 16:
			ring.append(Vector2(circle[0], circle[1]) + Vector2.from_angle(i * TAU / 16.0) * circle[2])
		result.append(ring)
	for name in SITES:
		if SITES[name].size() > 3:
			result.append(_plot(frame(name), SITES[name].slice(3)))
	for span in SPANS:
		result.append(_plot(Transform2D(deg_to_rad(span[2]), Vector2(span[0], span[1])), span.slice(3)))
	return result


static func _plot(place: Transform2D, reach: Array) -> PackedVector2Array:
	return place * PackedVector2Array([Vector2(reach[0], reach[2]), Vector2(reach[1], reach[2]),
		Vector2(reach[1], reach[3]), Vector2(reach[0], reach[3])])
