extends "res://flight/campaign/theatres/plan.gd"
## San Francisco Bay, in the frame of scenery/bay.gd: the invasion holds the peninsula and
## Marin, and wants the airfields across the water.
const Field := preload("res://scenery/airport/field.gd")
const Sites := preload("res://scenery/airport/sites.gd")


func _init() -> void:
	city = "bay"
	bounds = Rect2(-9900, -16000, 36400, 50900)
	view = Rect2(-9200, -15200, 35600, 50200)
	entries = [["leandro", "berkeley"], ["montara", "rafael"]]
	home = "kngz"
	carrier = Vector2(-7800, 3500)
	away = [Vector2(26300, -9000), Vector2(-9800, 34300)]
	away_title = "Travis"
	watch = "bruno"
	fleet_home = "montara"
	stations = [
		[[Task.CAP, Vector2(9500, 11500), 1500.0], [Task.CAP, Vector2(8000, -5500), 1500.0], [Task.AWACS, Vector2(23000, -4500), 9000.0],
			[Task.TANKER, Vector2(24000, 5000), 7200.0]],
		[[Task.CAP, Vector2(7500, 27000), 1500.0], [Task.CAP, Vector2(-3500, -10500), 1500.0], [Task.AWACS, Vector2(-7500, 33000), 9000.0]]]
	sweeps = [Vector2(9000, 24000), Vector2(9000, 4000)]
	fleets = [["Landing group", [Vector2(-6900, 27500), Vector2(-7900, 30500), Vector2(-7100, 33000), Vector2(-8600, 30200)]],
		["Surface group", [Vector2(-8300, 15500), Vector2(-7600, 19500), Vector2(-8900, 22500), Vector2(-9100, 18000)]]]
	archive = "user://campaign.war"
	grounds = "res://flight/campaign/theatres/bay.dat"
	relief = "res://flight/campaign/screen/relief/bay/"
	near = Vector4(-12999.81, -20007.22, 43006.17, 57995.68) # As relief/bake.py made them.
	wide = Vector4(-69984.11, -39993.24, 156023.78, 99990.47)
	streets = "res://scenery/region/glow.png"
	streets_rect = Vector4(-11354.435, -19644.94, 38643.66, 54101.12) # As in scenery/region/glow.gdshaderinc.
	name = "the Bay"
	title = "War for the Bay"
	story = "In the night an invasion fleet has landed at Montara. By morning its army holds the peninsula with San Francisco International, and Marin and Richmond across the water. San Francisco, Oakland and Alameda stand.\n\nThe war goes on by the clock, with or without you. Take a seat in any flight, or plan a mission of your own. Take their airfields and the Bay is free. Lose Alameda and it is over."
	summary = "One long war for San Francisco Bay, with or without you.\nTake a seat in any flight, or plan a mission of your own."
	order = "Capture every airfield of the invasion. Never lose Alameda."
	opening = "The invasion holds the peninsula and Marin. San Francisco and the East Bay stand."
	lost = "NAS Alameda has fallen. The war for the Bay is lost."
	won = "The last airfield of the invasion is ours. The war for the Bay is won."
	defeat = "NAS Alameda has fallen after %s. Nothing holds the invasion any longer, and the Bay is lost."
	victory = "The invasion has lost its last airfield after %s. Its army has nowhere left to go, and the Bay is free."
	short = {"San Francisco International": "SF International", "Oakland International": "Oakland Intl"}
	places = [
		# San Francisco.
		["presidio", "Presidio", Kind.TOWN, Vector2(1450, 2350), BLUE, 1.2, ["sausalito", "downtown", "sunset"]],
		["downtown", "Downtown San Francisco", Kind.TOWN, Vector2(6885, 3300), BLUE, 3.0, ["presidio", "mission", "treasure"]],
		["sunset", "Sunset", Kind.TOWN, Vector2(-1100, 7100), BLUE, 1.0, ["presidio", "mission", "daly"]],
		["mission", "Mission", Kind.TOWN, Vector2(5215, 7000), BLUE, 1.2, ["downtown", "sunset", "hunters", "daly"]],
		["hunters", "Hunters Point", Kind.PORT, Vector2(9000, 10250), BLUE, 1.4, ["mission", "south"]],
		["daly", "Daly City", Kind.TOWN, Vector2(900, 14300), BLUE, 1.2, ["sunset", "mission", "pacifica", "south", "bruno"]],
		["bruno", "San Bruno Mountain", Kind.RADAR, Vector2(3900, 14780), BLUE, 1.6, ["daly", "south"]],
		# The peninsula.
		["south", "South San Francisco", Kind.DEPOT, Vector2(7000, 18100), RED, 1.4, ["hunters", "daly", "bruno", "ksfo"]],
		["pacifica", "Pacifica", Kind.TOWN, Vector2(-600, 22700), RED, 1.0, ["daly", "montara"]],
		["ksfo", "San Francisco International", Kind.AIRFIELD, Vector2(10300, 21700), RED, 2.6, ["south", "burlingame"], "KSFO"],
		["burlingame", "Burlingame", Kind.POWER, Vector2(10200, 26300), RED, 1.0, ["ksfo", "mateo"]],
		["mateo", "San Mateo", Kind.HEADQUARTERS, Vector2(13600, 28700), RED, 1.8, ["burlingame", "ksql", "khaf"]],
		["ksql", "San Carlos", Kind.AIRFIELD, Vector2(19900, 33900), RED, 1.8, ["mateo"], "KSQL"],
		["summit", "Montara Mountain", Kind.RADAR, Vector2(300, 28280), RED, 1.4, ["montara"]],
		["montara", "Montara beachhead", Kind.PORT, Vector2(-3300, 30500), RED, 1.8, ["pacifica", "khaf", "summit"]],
		["khaf", "Half Moon Bay", Kind.AIRFIELD, Vector2(-1900, 33700), RED, 1.8, ["montara", "mateo"], "KHAF"],
		# Marin.
		["sausalito", "Sausalito", Kind.TOWN, Vector2(-750, -4500), RED, 1.2, ["presidio", "valley", "hill"]],
		["hill", "Hill 88", Kind.RADAR, Vector2(-4700, -1050), RED, 1.4, ["sausalito"]],
		["valley", "Mill Valley", Kind.TOWN, Vector2(-5400, -9300), RED, 1.0, ["sausalito", "rafael"]],
		["rafael", "San Rafael", Kind.DEPOT, Vector2(-3700, -13800), RED, 1.4, ["valley", "richmond"]],
		# The east side.
		["richmond", "Richmond refinery", Kind.DEPOT, Vector2(9900, -12300), RED, 1.6, ["rafael", "cerrito"]],
		["cerrito", "El Cerrito", Kind.TOWN, Vector2(14500, -10300), BLUE, 1.0, ["richmond", "berkeley"]],
		["berkeley", "Berkeley", Kind.TOWN, Vector2(17900, -5700), BLUE, 1.2, ["cerrito", "emeryville"]],
		["emeryville", "Emeryville", Kind.POWER, Vector2(16700, -1200), BLUE, 1.0, ["berkeley", "oakland", "port"]],
		["oakland", "Oakland", Kind.HEADQUARTERS, Vector2(18400, 1900), BLUE, 2.4, ["emeryville", "port", "kngz", "koak"]],
		["port", "Port of Oakland", Kind.PORT, Vector2(12800, 1650), BLUE, 1.6, ["emeryville", "oakland", "treasure"]],
		["treasure", "Treasure Island", Kind.DEPOT, Vector2(9450, -450), BLUE, 1.2, ["downtown", "port"]],
		["kngz", "NAS Alameda", Kind.AIRFIELD, Vector2(14100, 3600), BLUE, 3.0, ["oakland", "koak"], "KNGZ"],
		["koak", "Oakland International", Kind.AIRFIELD, Vector2(22000, 11300), BLUE, 2.2, ["oakland", "kngz", "leandro"], "KOAK"],
		["leandro", "San Leandro", Kind.TOWN, Vector2(25600, 13000), BLUE, 1.0, ["koak"]],
	]
	reserves = [
		[["1-161st Infantry", "Rifle"], ["1-303rd Cavalry", "Tank"], ["2-162nd Infantry", "Rifle"], ["1-82nd Cavalry", "Tank"],
			["1-206th Field Artillery", "Guns"], ["1-221st Cavalry", "Tank"], ["1-294th Infantry", "Rifle"], ["1-163rd Cavalry", "Tank"]],
		[["155th Naval Infantry", "Rifle"], ["59th Guards Tank", "Tank"], ["57th Motor Rifle", "Rifle"], ["218th Tank", "Tank"],
			["305th Artillery", "Guns"], ["60th Motor Rifle", "Rifle"], ["39th Motor Rifle", "Rifle"], ["5th Guards Tank", "Tank"],
			["64th Motor Rifle", "Rifle"], ["70th Motor Rifle", "Rifle"]]]


func squadrons(skill: int) -> Array:
	var blue := [["VFA-41 Black Aces", "Hornet", "kngz", 12], ["194th Fighter Squadron", "Falcon", "kngz", 12],
		["VF-31 Tomcatters", "Tomcat", "carrier", 10], ["391st Fighter Squadron", "Strike", "koak", 10],
		["163rd Fighter Squadron", "Warthog", "koak", 10], ["90th Fighter Squadron", "Raptor", "koak", 6],
		["VAW-117 Wallbangers", "E-2D", "away", 3], ["349th Refuelling Squadron", "KC-135", "away", 3]]
	var red := [["23rd Fighter Regiment", "Flanker", "ksfo", 14], ["159th Fighter Regiment", "Flanker", "ksfo", 10],
		["31st Guards Fighter Regiment", "Fulcrum", "ksql", 14], ["611th Fighter Regiment", "Flagon", "khaf", 10],
		["2457th Early Warning Base", "A-50", "away", 3]]
	if skill > 0:
		red.append(["14th Guards Fighter Regiment", "Felon", "ksql", 6])
	if skill > 1:
		red.append(["47th Bomber Regiment", "Flanker", "khaf", 12])
	return [blue, red]


func battalions(skill: int) -> Array:
	var blue := [["1-160th Infantry", "Rifle", "daly"], ["1-185th Armor", "Tank", "daly"], ["1-184th Infantry", "Rifle", "bruno"],
		["1-143rd Field Artillery", "Guns", "mission"], ["1st Light Armored", "Rifle", "presidio"], ["2-198th Armor", "Tank", "hunters"],
		["1-18th Cavalry", "Rifle", "cerrito"], ["3-116th Armor", "Tank", "berkeley"], ["1-144th Field Artillery", "Guns", "berkeley"],
		["Harbor Defense Battalion", "Rifle", "kngz"], ["1-149th Armor", "Tank", "koak"]]
	var red := [["336th Naval Infantry", "Rifle", "south"], ["1st Guards Tank", "Tank", "south"], ["61st Naval Infantry", "Rifle", "pacifica"],
		["13th Tank", "Tank", "ksfo"], ["288th Artillery", "Guns", "ksfo"], ["27th Motor Rifle", "Rifle", "mateo"],
		["810th Naval Infantry", "Rifle", "sausalito"], ["40th Naval Infantry", "Rifle", "valley"],
		["15th Motor Rifle", "Rifle", "richmond"], ["6th Tank", "Tank", "rafael"], ["232nd Rocket Artillery", "Guns", "richmond"]]
	if skill > 0:
		red.append(["423rd Motor Rifle", "Rifle", "khaf"])
	if skill > 1:
		red.append(["12th Guards Tank", "Tank", "montara"])
	return [blue, red]


func batteries(skill: int) -> Array:
	var blue := [["1st Bty, 1-43rd Air Defense", "Patriot", "kngz"], ["2nd Bty, 1-43rd Air Defense", "Patriot", "mission"],
		["1-204th Air Defense", "Avenger", "daly"], ["2-204th Air Defense", "Avenger", "koak"]]
	var red := [["1st Btn, 584th Guards", "Long", "burlingame"], ["531st Guards", "Medium", "ksfo"], ["1st Bty, 583rd", "Medium", "valley"],
		["2nd Bty, 583rd", "Medium", "khaf"], ["1st Bty, 1096th", "Point", "mateo"], ["2nd Bty, 1096th", "Point", "south"],
		["3rd Bty, 1096th", "Point", "richmond"], ["1st Bty, 933rd", "Flak", "ksfo"], ["2nd Bty, 933rd", "Flak", "sausalito"],
		["3rd Bty, 933rd", "Flak", "pacifica"]]
	if skill > 0:
		red.append_array([["2nd Btn, 584th Guards", "Long", "rafael"], ["4th Bty, 1096th", "Point", "ksql"]])
	if skill > 1:
		red.append_array([["3rd Bty, 583rd", "Medium", "richmond"], ["5th Bty, 1096th", "Point", "ksfo"], ["4th Bty, 933rd", "Flak", "summit"]])
	return [blue, red]


func strips(code: String) -> Array:
	if code == "KSFO":
		return Field.STRIPS
	return Sites.FIELDS.filter(func(field: Dictionary) -> bool: return field.code == code)[0].strips


# San Francisco keeps its other runways for the liners.
func spare(code: String) -> int:
	return 0 if code == "KSFO" else super(code)
