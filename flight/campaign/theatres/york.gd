extends "res://flight/campaign/theatres/plan.gd"
## New York, in the frame of scenery/nyc/geo.gd: the invasion holds most of Queens and
## Brooklyn. The East River is the front; both sides want the bridges.
const Sites := preload("res://scenery/nyc/airports/sites.gd")
const Geo := preload("res://scenery/nyc/geo.gd")
const Reserves := preload("res://scenery/nyc/landmarks/reserves.gd")
const TUNNELS := [[-74.0413, 40.7278, -74.0083, 40.7247], [-74.0215, 40.7658, -73.9990, 40.7583]] # Holland and Lincoln.

var _fields := Sites.fields()


func _init() -> void:
	city = "york"
	bounds = Rect2(-21600, -18600, 50400, 40200)
	view = Rect2(-19800, -17200, 46400, 39000)
	entries = [["newark", "kteb"], ["coney", "rockaway"]]
	home = "kewr"
	away = [Vector2(-20600, -17600), Vector2(27800, 20600)]
	away_title = "Stewart"
	watch = "todt"
	fleet_home = "coney"
	stations = [
		[[Task.CAP, Vector2(-2500, 3500), 1500.0], [Task.CAP, Vector2(4500, -10500), 1500.0], [Task.AWACS, Vector2(-16500, -10500), 9000.0],
			[Task.TANKER, Vector2(-18500, -3000), 7200.0]],
		[[Task.CAP, Vector2(9500, 6500), 1500.0], [Task.CAP, Vector2(15500, -2500), 1500.0], [Task.AWACS, Vector2(25000, 14500), 9000.0]]]
	sweeps = [Vector2(13000, 4000), Vector2(-1500, -3500)]
	fleets = [["Landing group", [Vector2(13500, 18600), Vector2(17500, 20300), Vector2(21500, 18900), Vector2(17500, 18000)]],
		["Surface group", [Vector2(-1500, 18200), Vector2(3500, 19600), Vector2(7500, 20600), Vector2(2500, 18300)]]]
	archive = "user://campaign-york.war"
	grounds = "res://flight/campaign/theatres/york.dat"
	relief = "res://flight/campaign/screen/relief/york/"
	near = Vector4(-24506.29, -21506.41, 55997.81, 45998.20) # As relief/bake.py made them.
	wide = Vector4(-79996.88, -62026.56, 170022.34, 123995.16)
	streets = "res://flight/campaign/screen/relief/york/streets.png"
	streets_rect = Vector4(-22260, -22260, 51940, 44520)
	for ends: Array in TUNNELS + Reserves.BRIDGES:
		crossings.append([Geo.project(ends[0], ends[1]), Geo.project(ends[2], ends[3])])
	name = "New York"
	title = "War for New York"
	story = "In the night an invasion fleet has landed on Coney Island and the Rockaways. By morning its army holds most of Queens and Brooklyn with Kennedy and LaGuardia, and has crossed the Narrows to Staten Island. Manhattan, the Bronx and New Jersey stand.\n\nThe war goes on by the clock, with or without you. Take a seat in any flight, or plan a mission of your own. Take their airfields and New York is free. Lose Newark and it is over."
	summary = "One long war for New York, with or without you.\nTake a seat in any flight, or plan a mission of your own."
	order = "Capture every airfield of the invasion. Never lose Newark."
	opening = "The invasion holds most of Queens and Brooklyn. Manhattan, the Bronx and New Jersey stand."
	lost = "Newark Liberty has fallen. The war for New York is lost."
	won = "The last airfield of the invasion is ours. The war for New York is won."
	defeat = "Newark Liberty has fallen after %s. Nothing holds the invasion any longer, and New York is lost."
	victory = "The invasion has lost its last airfield after %s. Its army has nowhere left to go, and New York is free."
	short = {"Floyd Bennett Field": "Floyd Bennett"}
	places = [
		# New Jersey.
		["kewr", "Newark Liberty", Kind.AIRFIELD, Vector2(-14060, 2670), BLUE, 3.0, ["newark", "elizabeth"], "KEWR"],
		["newark", "Newark", Kind.HEADQUARTERS, Vector2(-14020, -2620), BLUE, 2.4, ["kewr", "kearny"]],
		["elizabeth", "Elizabeth", Kind.TOWN, Vector2(-16550, 5560), BLUE, 1.2, ["kewr", "bayway", "howland"]],
		["bayway", "Bayway refinery", Kind.DEPOT, Vector2(-17650, 8450), BLUE, 1.4, ["elizabeth"]],
		["kearny", "Kearny", Kind.POWER, Vector2(-8790, -2900), BLUE, 1.0, ["newark", "jersey"]],
		["jersey", "Jersey City", Kind.TOWN, Vector2(-4570, -1230), BLUE, 1.2, ["kearny", "bayonne", "secaucus", "battery"]],
		["bayonne", "Bayonne", Kind.TOWN, Vector2(-8960, 5120), BLUE, 1.0, ["jersey", "howland"]],
		["secaucus", "Secaucus", Kind.DEPOT, Vector2(-5240, -7920), BLUE, 1.2, ["jersey", "kteb", "midtown"]],
		["kteb", "Teterboro", Kind.AIRFIELD, Vector2(-4860, -15170), BLUE, 2.2, ["secaucus", "harlem"], "KTEB"],
		# Staten Island.
		["howland", "Howland Hook", Kind.PORT, Vector2(-14700, 8450), BLUE, 1.4, ["elizabeth", "bayonne", "todt"]],
		["todt", "Todt Hill", Kind.RADAR, Vector2(-8530, 12680), BLUE, 1.6, ["howland", "wadsworth"]],
		["wadsworth", "Fort Wadsworth", Kind.TOWN, Vector2(-4570, 12400), RED, 1.2, ["todt", "ridge"]],
		# Manhattan and the Bronx.
		["battery", "Lower Manhattan", Kind.TOWN, Vector2(-470, 440), BLUE, 3.0, ["jersey", "midtown", "brooklyn", "williamsburg"]],
		["midtown", "Midtown Manhattan", Kind.TOWN, Vector2(1770, -4680), BLUE, 2.2, ["battery", "secaucus", "central", "island"]],
		["central", "Central Park", Kind.DEPOT, Vector2(3160, -7530), BLUE, 1.4, ["midtown", "harlem"]],
		["harlem", "Harlem", Kind.TOWN, Vector2(4970, -10700), BLUE, 1.2, ["central", "kteb", "hunts", "astoria"]],
		["hunts", "Hunts Point", Kind.PORT, Vector2(10800, -10700), BLUE, 1.6, ["harlem", "throgs"]],
		["throgs", "Throgs Neck", Kind.TOWN, Vector2(15100, -12380), BLUE, 1.0, ["hunts", "whitestone"]],
		# Brooklyn.
		["brooklyn", "Downtown Brooklyn", Kind.TOWN, Vector2(1600, 2440), BLUE, 1.6, ["battery", "williamsburg", "hook", "prospect"]],
		["williamsburg", "Williamsburg", Kind.TOWN, Vector2(4130, 110), BLUE, 1.2, ["battery", "brooklyn", "island", "forest"]],
		["hook", "Red Hook", Kind.PORT, Vector2(-600, 4230), RED, 1.4, ["brooklyn", "ridge"]],
		["ridge", "Bay Ridge", Kind.TOWN, Vector2(-1700, 9350), RED, 1.2, ["hook", "wadsworth", "prospect", "coney"]],
		["prospect", "Prospect Park", Kind.DEPOT, Vector2(2950, 5900), RED, 1.4, ["brooklyn", "ridge", "canarsie", "coney"]],
		["coney", "Coney Island beachhead", Kind.PORT, Vector2(2440, 15000), RED, 1.8, ["ridge", "prospect", "knop"]],
		["canarsie", "Canarsie", Kind.TOWN, Vector2(8770, 8010), RED, 1.0, ["prospect", "knop", "forest", "kjfk"]],
		["knop", "Floyd Bennett Field", Kind.AIRFIELD, Vector2(9620, 13510), RED, 1.8, ["coney", "canarsie", "tilden"], "KNOP"],
		# Queens and the Rockaways.
		["tilden", "Fort Tilden", Kind.RADAR, Vector2(9790, 16680), RED, 1.4, ["knop", "rockaway"]],
		["rockaway", "Rockaway beachhead", Kind.PORT, Vector2(15100, 14570), RED, 1.6, ["tilden", "kjfk"]],
		["kjfk", "John F. Kennedy", Kind.AIRFIELD, Vector2(18900, 8230), RED, 2.6, ["canarsie", "jamaica", "rockaway", "belmont"], "KJFK"],
		["belmont", "Belmont Park", Kind.DEPOT, Vector2(23800, -120), RED, 1.4, ["kjfk", "jamaica"]],
		["jamaica", "Jamaica", Kind.POWER, Vector2(17470, 1330), RED, 1.0, ["kjfk", "belmont", "forest", "flushing"]],
		["forest", "Forest Park", Kind.HEADQUARTERS, Vector2(11980, 1550), RED, 1.8, ["williamsburg", "canarsie", "jamaica", "elmhurst"]],
		["elmhurst", "Elmhurst", Kind.TOWN, Vector2(10120, -3120), RED, 1.0, ["island", "forest", "klga", "flushing"]],
		["island", "Long Island City", Kind.TOWN, Vector2(5230, -3680), BLUE, 1.4, ["midtown", "williamsburg", "astoria", "elmhurst"]],
		["astoria", "Astoria", Kind.POWER, Vector2(7680, -7920), RED, 1.0, ["harlem", "island", "klga"]],
		["klga", "LaGuardia", Kind.AIRFIELD, Vector2(10970, -6970), RED, 2.2, ["astoria", "elmhurst", "flushing"], "KLGA"],
		["flushing", "Flushing", Kind.TOWN, Vector2(14680, -5020), RED, 1.2, ["klga", "elmhurst", "whitestone", "jamaica"]],
		["whitestone", "Whitestone", Kind.TOWN, Vector2(16120, -8250), RED, 1.2, ["throgs", "flushing", "totten"]],
		["totten", "Fort Totten", Kind.RADAR, Vector2(19070, -8700), RED, 1.4, ["whitestone"]],
	]
	reserves = [
		[["1-107th Infantry", "Rifle"], ["1-151st Armor", "Tank"], ["1-110th Infantry", "Rifle"], ["1-150th Cavalry", "Tank"],
			["1-107th Field Artillery", "Guns"], ["1-278th Cavalry", "Tank"], ["1-181st Infantry", "Rifle"], ["1-172nd Cavalry", "Tank"]],
		[["879th Naval Infantry", "Rifle"], ["26th Tank", "Tank"], ["752nd Motor Rifle", "Rifle"], ["237th Tank", "Tank"],
			["291st Artillery", "Guns"], ["245th Motor Rifle", "Rifle"], ["488th Motor Rifle", "Rifle"], ["68th Guards Tank", "Tank"],
			["252nd Motor Rifle", "Rifle"], ["102nd Motor Rifle", "Rifle"]]]


func squadrons(skill: int) -> Array:
	var blue := [["VFA-211 Checkmates", "Hornet", "kewr", 12], ["119th Fighter Squadron", "Falcon", "kewr", 12],
		["335th Fighter Squadron", "Strike", "kewr", 10], ["131st Fighter Squadron", "Eagle", "kteb", 10],
		["104th Fighter Squadron", "Warthog", "kteb", 10], ["134th Fighter Squadron", "Lightning", "kteb", 6],
		["VAW-126 Seahawks", "E-2D", "away", 3], ["141st Refuelling Squadron", "KC-135", "away", 3]]
	var red := [["790th Fighter Regiment", "Flanker", "kjfk", 14], ["22nd Guards Fighter Regiment", "Flanker", "kjfk", 10],
		["120th Fighter Regiment", "Fulcrum", "klga", 14], ["265th Fighter Regiment", "Flagon", "knop", 10],
		["144th Early Warning Regiment", "A-50", "away", 3]]
	if skill > 0:
		red.append(["19th Guards Fighter Regiment", "Felon", "knop", 6])
	if skill > 1:
		red.append(["277th Bomber Regiment", "Flanker", "kjfk", 8])
	return [blue, red]


func battalions(_skill: int) -> Array:
	var blue := [["1-101st Cavalry", "Rifle", "todt"], ["2-113th Infantry", "Rifle", "howland"], ["1-102nd Cavalry", "Tank", "elizabeth"],
		["1-69th Infantry", "Rifle", "brooklyn"], ["2-108th Infantry", "Rifle", "williamsburg"], ["3-103rd Armor", "Tank", "brooklyn"],
		["1-258th Field Artillery", "Guns", "battery"], ["1-104th Cavalry", "Tank", "island"], ["1-109th Infantry", "Rifle", "island"],
		["3-112th Field Artillery", "Guns", "midtown"], ["1-127th Armor", "Tank", "harlem"], ["1-105th Infantry", "Rifle", "throgs"],
		["Port Authority Battalion", "Rifle", "kewr"], ["1-114th Infantry", "Rifle", "kteb"]]
	var red := [["177th Naval Infantry", "Rifle", "wadsworth"], ["382nd Naval Infantry", "Rifle", "hook"], ["4th Guards Tank", "Tank", "prospect"],
		["275th Artillery", "Guns", "prospect"], ["727th Naval Infantry", "Rifle", "ridge"], ["136th Guards Motor Rifle", "Rifle", "forest"],
		["239th Guards Tank", "Tank", "forest"], ["19th Motor Rifle", "Rifle", "elmhurst"], ["503rd Motor Rifle", "Rifle", "astoria"],
		["944th Artillery", "Guns", "elmhurst"], ["693rd Motor Rifle", "Rifle", "whitestone"], ["100th Tank", "Tank", "flushing"],
		["291st Motor Rifle", "Rifle", "kjfk"]]
	return [blue, red]


func batteries(skill: int) -> Array:
	var blue := [["1st Bty, 1-7th Air Defense", "Patriot", "kewr"], ["2nd Bty, 1-7th Air Defense", "Patriot", "central"],
		["1-263rd Air Defense", "Avenger", "battery"], ["2-263rd Air Defense", "Avenger", "kteb"]]
	var red := [["1st Btn, 1488th", "Long", "jamaica"], ["1st Bty, 1259th", "Medium", "kjfk"], ["2nd Bty, 1259th", "Medium", "prospect"],
		["3rd Bty, 1259th", "Medium", "klga"], ["1st Bty, 1536th", "Point", "forest"], ["2nd Bty, 1536th", "Point", "coney"],
		["3rd Bty, 1536th", "Point", "whitestone"], ["1st Bty, 538th", "Flak", "klga"], ["2nd Bty, 538th", "Flak", "hook"],
		["3rd Bty, 538th", "Flak", "wadsworth"]]
	if skill > 0:
		red.append_array([["2nd Btn, 1488th", "Long", "coney"], ["4th Bty, 1536th", "Point", "knop"]])
	if skill > 1:
		red.append_array([["4th Bty, 1259th", "Medium", "whitestone"], ["5th Bty, 1536th", "Point", "kjfk"], ["4th Bty, 538th", "Flak", "totten"]])
	return [blue, red]


func strips(code: String) -> Array:
	return _fields.filter(func(field: Dictionary) -> bool: return field.code == code)[0].strips
