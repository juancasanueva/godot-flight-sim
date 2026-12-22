extends RefCounted
## Where the landmark models stand, shared by the survey and the runtime.
## Longitude, latitude, heading in degrees (the model's X axis, from east
## towards south) and the ground kept clear in that frame, in metres: west,
## east, north, south. Mapped buildings inside it are left to the model.
const SITES := {
	# Midtown
	"EmpireState": [-73.985670, 40.748435, 29.0, -66, 66, -32, 32],
	"Chrysler": [-73.975345, 40.751608, 29.0, -31, 31, -33, 33],
	"OneVanderbilt": [-73.978543, 40.752971, 28.4, -33, 33, -31, 31],
	"Rockefeller": [-73.979649, 40.759162, 28.9, -82, 82, -30, 30],
	"MetLife": [-73.976658, 40.753507, 29.1, -46, 46, -58, 58],
	"GrandCentral": [-73.977281, 40.752652, 29.2, -62, 62, -52, 54],
	"Citigroup": [-73.969900, 40.758315, 29.2, -56, 56, -32, 32],
	"BankOfAmerica": [-73.984716, 40.755556, 29.2, -67, 67, -32, 32],
	"Park432": [-73.971848, 40.761696, 28.4, -20, 20, -23, 23],
	"Steinway": [-73.977545, 40.764848, 28.5, -10, 10, -22, 22],
	"CentralParkTower": [-73.981027, 40.766412, 28.9, -31, 31, -32, 32],
	"One57": [-73.978952, 40.765540, 28.9, -30, 30, -32, 32],
	"UnitedNations": [-73.968095, 40.748928, 28.9, -66, 70, -190, 78],
	"Flatiron": [-73.989577, 40.741032, 29.0, -16, 16, -30, 30],
	"Garden": [-73.993486, 40.750526, 27.1, -74, 74, -66, 66],
	"NewYorkTimes": [-73.989729, 40.755917, 29.1, -63, 63, -32, 32],
	"HudsonYards": [-74.000575, 40.753938, 29.3, -60, 60, -32, 32],
	"Vessel": [-74.002156, 40.753807, 28.9, -26, 26, -26, 26],
	"StPatricks": [-73.976080, 40.758473, 28.9, -66, 70, -30, 30],
	"Guggenheim": [-73.958887, 40.783000, 28.9, -22, 30, -33, 33],
	"MetropolitanLife": [-73.986931, 40.740894, 29.0, -66, 66, -32, 32],
	"OneTimesSquare": [-73.986559, 40.756227, 14.0, -10, 10, -25, 25],
	"Hearst": [-73.983621, 40.766560, 29.2, -32, 32, -32, 32],
	"ColumbusCircle": [-73.982863, 40.768417, 29.0, -76, 76, -66, 66],
	"Via57": [-73.993028, 40.771464, 29.1, -77, 77, -32, 32],
	"SanRemo": [-73.975222, 40.778044, 29.0, -27, 27, -33, 33],
	"Waldorf": [-73.973363, 40.756503, 28.8, -64, 64, -32, 32],
	"Lipstick": [-73.968865, 40.757892, 28.7, -18, 18, -31, 31],
	# Lower Manhattan, Jersey City and Brooklyn
	"OneWorld": [-74.013189, 40.713000, 27.0, -34, 34, -34, 34],
	"SevenWTC": [-74.012078, 40.713397, 11.0, -27, 27, -42, 42],
	"ThreeWTC": [-74.011692, 40.710985, 27.0, -49, 49, -31, 31],
	"FourWTC": [-74.012018, 40.710325, 29.0, -43, 43, -32, 32],
	"Oculus": [-74.011421, 40.711542, 36.2, -56, 56, -23, 23],
	"Memorial": [-74.013300, 40.711500, 28.4, 0, 0, 0, 0],
	"Woolworth": [-74.008334, 40.712455, 31.2, -31, 31, -24, 24],
	"Beekman": [-74.005564, 40.710883, -38.0, -30, 30, -32, 32],
	"WallStreet40": [-74.009802, 40.707029, 36.9, -36, 36, -32, 32],
	"PineStreet70": [-74.007710, 40.706470, 37.3, -40, 40, -21, 21],
	"Leonard56": [-74.006260, 40.717641, 30.7, -21, 21, -19, 19],
	"Municipal": [-74.003688, 40.712929, 36.0, -28, 28, -56, 56],
	"HudsonStreet30": [-74.033985, 40.713037, 7.0, -50, 50, -32, 32],
	"BrooklynTower": [-73.982305, 40.690383, 32.9, -33, 33, -55, 55],
	"Barclays": [-73.975415, 40.682557, 15.4, -104, 104, -76, 76],
	"Williamsburgh": [-73.977720, 40.685512, -7.3, -16, 16, -31, 31],
	# The rest of the city
	"YankeeStadium": [-73.926487, 40.829650, 23.8, -118, 126, -128, 128],
	"CitiField": [-73.845830, 40.757080, 0.0, -112, 112, -118, 122],
	"TennisCenter": [-73.847043, 40.749892, -23.7, -86, 86, -86, 86],
	"Fairground": [-73.845000, 40.746400, 0.0, -48, 48, -48, 48],
	"ConeyIsland": [-73.984409, 40.572985, 0.0, -16, 16, -16, 16],
	"RiversideChurch": [-73.962892, 40.811957, 29.2, -31, 31, -49, 49],
	"StJohnDivine": [-73.961649, 40.803792, 28.3, -93, 93, -42, 42],
	"Intrepid": [-74.000822, 40.764737, 29.6, -140, 140, -32, 32],
	"EllisIsland": [-74.039461, 40.699162, 44.2, -60, 60, -34, 34],
	"LittleIsland": [-74.010100, 40.742000, 0.0, 0, 0, 0, 0],
	"HellGate": [-73.921500, 40.782200, 0.0, 0, 0, 0, 0],
}
## Ground cleared for parts that stand away from their model's own site.
const CLEARINGS := [
	[-73.979120, 40.573990, 0.0, -24, 24, -10, 10], # Wonder Wheel
	[-73.977776, 40.574290, 0.0, -30, 30, -70, 70], # Cyclone
	[-73.844242, 40.743600, 0.0, -60, 90, -44, 44], # New York State Pavilion
	[-73.983440, 40.570115, 0.0, -36, 36, -10, 10], # Steeplechase Pier
	[-74.011104, 40.712133, 29.0, -40, 40, -32, 32], # 2 World Trade Center, mapped but never built
]
const LIBERTY := [-74.04450, 40.68925, 56]
const WILLIAMSBURG := 2 # The bridge that also carries the J train.
const BRIDGES := [
	[-74.00417, 40.71191, -73.98964, 40.70040, 27], # Brooklyn
	[-73.99464, 40.71448, -73.98538, 40.69782, 37], # Manhattan
	[-73.98580, 40.71773, -73.96110, 40.71025, 39], # Williamsburg
	[-73.96262, 40.76036, -73.94081, 40.75088, 32], # Queensboro
	[-73.96065, 40.85323, -73.94139, 40.84944, 47], # George Washington
	[-74.05929, 40.60191, -74.03180, 40.61076, 34], # Verrazzano-Narrows
	[-73.93000, 40.78400, -73.92290, 40.77470, 32], # Robert F. Kennedy
	[-73.83602, 40.81185, -73.82509, 40.79480, 30], # Bronx-Whitestone
	[-73.79545, 40.81407, -73.79300, 40.79123, 32], # Throgs Neck
	[-74.14526, 40.63424, -74.13880, 40.64930, 26], # Bayonne
	[-74.20530, 40.64000, -74.18706, 40.63037, 44], # Goethals
	[-73.92516, 40.87581, -73.91903, 40.87977, 26], # Henry Hudson
]


## The cleared ground of every model in map metres.
static func plots(geo: GDScript) -> Array[PackedVector2Array]:
	var result: Array[PackedVector2Array] = []
	for site: Array in SITES.values() + CLEARINGS:
		if site[4] == site[3]:
			continue
		var frame := Transform2D(deg_to_rad(site[2]), geo.project(site[0], site[1]))
		result.append(frame * PackedVector2Array([Vector2(site[3], site[5]), Vector2(site[4], site[5]),
				Vector2(site[4], site[6]), Vector2(site[3], site[6])]))
	return result
