extends "res://flight/campaign/theatres/plan.gd"
## Cape Town, in the frame of scenery/cape/geo.gd: the invasion has landed on False Bay and
## holds the Cape Flats. Table Mountain and its range cover the west of the city.
const Sites := preload("res://scenery/cape/airports/sites.gd")

var _fields := Sites.fields()


func _init() -> void:
	city = "cape"
	bounds = Rect2(-23700, -23700, 47400, 47400)
	view = Rect2(-21600, -21400, 44800, 45000)
	entries = [["blouberg", "durbanville"], ["strand", "macassar"]]
	home = "fayp"
	away = [Vector2(-9500, -22700), Vector2(22700, 22700)]
	away_title = "Langebaanweg"
	watch = "silvermine"
	fleet_home = "strand"
	ridge = 1090.0
	mountains = true
	date = "2026-12-21" # Summer south of the equator.
	stations = [
		[[Task.CAP, Vector2(-3000, -2000), 1500.0], [Task.CAP, Vector2(8000, -13000), 1500.0], [Task.AWACS, Vector2(-1500, -20500), 9000.0],
			[Task.TANKER, Vector2(6500, -20500), 7200.0]],
		[[Task.CAP, Vector2(2500, 11000), 1500.0], [Task.CAP, Vector2(14500, 1500), 1500.0], [Task.AWACS, Vector2(20500, 20500), 9000.0]]]
	sweeps = [Vector2(6500, 6500), Vector2(-3500, -2500)]
	fleets = [["Landing group", [Vector2(3500, 20500), Vector2(9500, 22300), Vector2(15000, 20800), Vector2(9500, 19300)]],
		["Surface group", [Vector2(-21500, -8500), Vector2(-20500, -2500), Vector2(-22800, 3500), Vector2(-23200, -3500)]]]
	archive = "user://campaign-cape.war"
	grounds = "res://flight/campaign/theatres/cape.dat"
	crossings = [[Vector2(-11300, -4100), Vector2(-14820, -15830)], # The boat to Robben Island, and the galleries of Chapman's Peak.
		[Vector2(-17279, 15207), Vector2(-17270, 15243)], [Vector2(-17441, 16020), Vector2(-17439, 16062)], [Vector2(-17449, 16083), Vector2(-17590, 16226)]]
	relief = "res://flight/campaign/screen/relief/cape/"
	near = Vector4(-27505.85, -26507.08, 54995.85, 52998.30) # As relief/bake.py made them.
	wide = Vector4(-85989.47, -62018.95, 171978.94, 123974.49)
	streets = "res://flight/campaign/screen/relief/cape/streets.png"
	streets_rect = Vector4(-24351, -24351, 48702, 48702)
	name = "Cape Town"
	title = "War for Cape Town"
	story = "In the night an invasion fleet has landed on the beaches of False Bay and on Robben Island. By morning its army holds the Cape Flats with Cape Town International, and stands before Bellville and the southern suburbs. The city, the harbour and the mountains stand.\n\nThe war goes on by the clock, with or without you. Take a seat in any flight, or plan a mission of your own. Take their airfields and Cape Town is free. Lose Ysterplaat and it is over."
	summary = "One long war for Cape Town, with or without you.\nTake a seat in any flight, or plan a mission of your own."
	order = "Capture every airfield of the invasion. Never lose Ysterplaat."
	opening = "The invasion holds the Cape Flats and Robben Island. The city, the harbour and the mountains stand."
	lost = "Ysterplaat has fallen. The war for Cape Town is lost."
	won = "The last airfield of the invasion is ours. The war for Cape Town is won."
	defeat = "Ysterplaat has fallen after %s. Nothing holds the invasion any longer, and Cape Town is lost."
	victory = "The invasion has lost its last airfield after %s. Its army has nowhere left to go, and Cape Town is free."
	short = {"Cape Town International": "Cape Town Intl"}
	places = [
		# Around Table Bay.
		["fayp", "Ysterplaat", Kind.AIRFIELD, Vector2(-4610, -4550), BLUE, 3.0, ["salt", "refinery", "wing"], "FAYP"],
		["wing", "Wingfield", Kind.AIRFIELD, Vector2(-1190, -3940), BLUE, 2.2, ["fayp", "goodwood", "pinelands"], "FAWF"],
		["salt", "Salt River", Kind.DEPOT, Vector2(-7470, -1650), BLUE, 1.4, ["fayp", "harbour", "castle", "pinelands", "newlands"]],
		["harbour", "Table Bay Harbour", Kind.PORT, Vector2(-9510, -2990), BLUE, 2.0, ["salt", "castle", "robben"]],
		["castle", "City Bowl", Kind.TOWN, Vector2(-11440, -1820), BLUE, 3.0, ["salt", "harbour", "seapoint", "camps"]],
		["seapoint", "Sea Point", Kind.TOWN, Vector2(-14680, -2820), BLUE, 1.0, ["castle", "camps"]],
		["robben", "Robben Island", Kind.RADAR, Vector2(-16250, -15280), RED, 1.4, ["harbour"]],
		# Behind the mountains.
		["camps", "Camps Bay", Kind.TOWN, Vector2(-15320, 1180), BLUE, 1.0, ["castle", "seapoint", "hout"]],
		["hout", "Hout Bay", Kind.PORT, Vector2(-17720, 11210), BLUE, 1.4, ["camps", "constantia", "noordhoek"]],
		["noordhoek", "Noordhoek", Kind.TOWN, Vector2(-15420, 18010), BLUE, 1.0, ["hout", "silvermine", "fish"]],
		["silvermine", "Silvermine", Kind.RADAR, Vector2(-11720, 16000), BLUE, 1.6, ["noordhoek", "constantia"]],
		# The southern suburbs.
		["constantia", "Constantia", Kind.TOWN, Vector2(-10340, 8760), BLUE, 1.2, ["hout", "silvermine", "newlands", "young", "retreat"]],
		["newlands", "Newlands", Kind.TOWN, Vector2(-7660, 3190), BLUE, 1.4, ["salt", "constantia", "athlone", "young"]],
		["young", "Youngsfield", Kind.AIRFIELD, Vector2(-5070, 6750), RED, 2.0, ["newlands", "constantia", "athlone", "philippi", "retreat"], "FAYF"],
		["retreat", "Retreat", Kind.TOWN, Vector2(-6640, 12990), RED, 1.2, ["constantia", "young", "muizenberg"]],
		["muizenberg", "Muizenberg beachhead", Kind.PORT, Vector2(-6370, 17450), RED, 1.6, ["retreat", "fish", "strand"]],
		["fish", "Fish Hoek", Kind.TOWN, Vector2(-10890, 21580), RED, 1.0, ["muizenberg", "noordhoek"]],
		# The northern suburbs.
		["pinelands", "Pinelands", Kind.HEADQUARTERS, Vector2(-3410, -820), BLUE, 2.4, ["wing", "salt", "athlone", "langa"]],
		["goodwood", "Goodwood", Kind.DEPOT, Vector2(1020, -4050), BLUE, 1.4, ["wing", "acacia", "bellville", "langa"]],
		["acacia", "Acacia power station", Kind.POWER, Vector2(-450, -7270), BLUE, 1.0, ["goodwood", "refinery"]],
		["refinery", "Milnerton refinery", Kind.DEPOT, Vector2(-1470, -10610), BLUE, 1.4, ["fayp", "acacia", "blouberg", "durbanville"]],
		["blouberg", "Bloubergstrand", Kind.TOWN, Vector2(-6730, -14950), BLUE, 1.0, ["refinery"]],
		["bellville", "Bellville", Kind.TOWN, Vector2(7860, -4830), BLUE, 1.8, ["goodwood", "tygerberg", "durbanville", "belhar", "kuils"]],
		["tygerberg", "Tygerberg Hill", Kind.RADAR, Vector2(4720, -7500), BLUE, 1.6, ["bellville"]],
		["durbanville", "Durbanville", Kind.TOWN, Vector2(9700, -12280), BLUE, 1.2, ["bellville", "refinery", "kraai", "fisan"]],
		["fisan", "Fisantekraal", Kind.RADAR, Vector2(17090, -18170), RED, 1.4, ["durbanville", "kraai"]],
		["kraai", "Kraaifontein", Kind.DEPOT, Vector2(16170, -10390), RED, 1.4, ["durbanville", "fisan", "kuils"]],
		# The Cape Flats.
		["langa", "Langa", Kind.TOWN, Vector2(-1380, 180), BLUE, 1.2, ["pinelands", "goodwood", "athlone", "gugu"]],
		["athlone", "Athlone", Kind.TOWN, Vector2(-3590, 2520), BLUE, 1.2, ["pinelands", "newlands", "langa", "young", "gugu"]],
		["gugu", "Gugulethu", Kind.TOWN, Vector2(2320, 4410), RED, 1.2, ["langa", "athlone", "fact", "philippi"]],
		["fact", "Cape Town International", Kind.AIRFIELD, Vector2(5190, 3300), RED, 2.6, ["gugu", "belhar", "philippi"], "FACT"],
		["belhar", "Belhar", Kind.DEPOT, Vector2(7400, 180), RED, 1.4, ["bellville", "fact", "kuils"]],
		["kuils", "Kuils River", Kind.TOWN, Vector2(12470, -930), RED, 1.2, ["bellville", "belhar", "kraai", "eerste"]],
		["philippi", "Philippi", Kind.POWER, Vector2(1390, 7200), RED, 1.0, ["gugu", "young", "fact", "strand", "mitchells"]],
		["mitchells", "Mitchells Plain", Kind.DEPOT, Vector2(6750, 11660), RED, 1.4, ["philippi", "strand", "khaye"]],
		["strand", "Strandfontein beachhead", Kind.PORT, Vector2(1020, 15220), RED, 1.8, ["muizenberg", "philippi", "mitchells"]],
		["khaye", "Khayelitsha", Kind.TOWN, Vector2(12010, 10760), RED, 1.2, ["mitchells", "eerste", "macassar"]],
		["eerste", "Eerste River", Kind.HEADQUARTERS, Vector2(16630, 6860), RED, 1.8, ["kuils", "khaye", "macassar"]],
		["macassar", "Macassar beachhead", Kind.PORT, Vector2(19860, 13550), RED, 1.6, ["khaye", "eerste"]],
	]
	reserves = [
		[["1 Parachute Battalion", "Rifle"], ["1 South African Tank Regiment", "Tank"], ["4 South African Infantry", "Rifle"],
			["Pretoria Armour Regiment", "Tank"], ["4 Artillery Regiment", "Guns"], ["1 Special Service Battalion", "Tank"],
			["King Shaka Regiment", "Rifle"], ["Molapo Armoured Regiment", "Tank"]],
		[["1160th Naval Infantry", "Rifle"], ["124th Tank", "Tank"], ["111th Motor Rifle", "Rifle"], ["10th Tank", "Tank"],
			["244th Artillery", "Guns"], ["117th Guards Motor Rifle", "Rifle"], ["33rd Motor Rifle", "Rifle"], ["93rd Guards Tank", "Tank"],
			["255th Guards Motor Rifle", "Rifle"], ["430th Motor Rifle", "Rifle"]]]


# Ysterplaat has one runway, so few others share it with the player.
func squadrons(skill: int) -> Array:
	var blue := [["2 Squadron", "Gripen", "fayp", 12], ["3 Squadron", "Falcon", "wing", 12], ["1 Squadron", "Mirage", "wing", 10],
		["24 Squadron", "Strike", "wing", 10], ["4 Squadron", "Warthog", "wing", 10], ["5 Squadron", "Lightning", "wing", 6],
		["35 Squadron", "E-2D", "away", 3], ["60 Squadron", "KC-135", "away", 3]]
	var red := [["38th Fighter Regiment", "Flanker", "fact", 14], ["3rd Guards Fighter Regiment", "Flanker", "fact", 10],
		["85th Guards Fighter Regiment", "Fulcrum", "fact", 14], ["62nd Fighter Regiment", "Flagon", "young", 10],
		["610th Early Warning Centre", "A-50", "away", 3]]
	if skill > 0:
		red.append(["9th Guards Fighter Regiment", "Felon", "fact", 6])
	if skill > 1:
		red.append(["559th Bomber Regiment", "Flanker", "fact", 8])
	return [blue, red]


func battalions(skill: int) -> Array:
	var blue := [["Cape Town Highlanders", "Rifle", "athlone"], ["Chief Langalibalele Rifles", "Rifle", "langa"],
		["Blaauwberg Armour Regiment", "Tank", "pinelands"], ["Nelson Mandela Artillery Regiment", "Guns", "salt"],
		["General Jan Smuts Regiment", "Rifle", "newlands"], ["9 South African Infantry", "Rifle", "bellville"],
		["Umvoti Mounted Rifles", "Tank", "bellville"], ["Sandfontein Artillery Regiment", "Guns", "goodwood"],
		["Maritime Reaction Squadron", "Rifle", "silvermine"], ["Chief Makhanda Regiment", "Rifle", "constantia"],
		["Bambatha Rifles", "Rifle", "durbanville"], ["Queen Nandi Mounted Rifles", "Tank", "newlands"],
		["Harbour Protection Battalion", "Rifle", "harbour"], ["Airfield Protection Squadron", "Rifle", "fayp"]]
	var red := [["165th Naval Infantry", "Rifle", "retreat"], ["390th Naval Infantry", "Rifle", "young"], ["1st Tank", "Tank", "young"],
		["150th Artillery", "Guns", "philippi"], ["7th Guards Motor Rifle", "Rifle", "gugu"], ["60th Guards Tank", "Tank", "fact"],
		["394th Motor Rifle", "Rifle", "belhar"], ["381st Artillery", "Guns", "fact"], ["70th Guards Motor Rifle", "Rifle", "kuils"],
		["218th Tank", "Tank", "kuils"], ["59th Motor Rifle", "Rifle", "kraai"], ["47th Naval Infantry", "Rifle", "fish"],
		["61st Raiding Regiment", "Rifle", "robben"]]
	if skill > 0:
		red.append(["56th Guards Airborne", "Rifle", "fact"])
	if skill > 1:
		red.append(["20th Guards Tank", "Tank", "kuils"])
	return [blue, red]


func batteries(skill: int) -> Array:
	var blue := [["1st Bty, 10 Anti-Aircraft", "Patriot", "fayp"], ["2nd Bty, 10 Anti-Aircraft", "Patriot", "castle"],
		["1st Bty, Autshumato", "Avenger", "newlands"], ["2nd Bty, Autshumato", "Avenger", "wing"]]
	var red := [["1st Btn, 1537th", "Long", "mitchells"], ["1st Bty, 1721st", "Medium", "fact"], ["2nd Bty, 1721st", "Medium", "young"],
		["3rd Bty, 1721st", "Medium", "robben"], ["1st Bty, 1571st", "Point", "eerste"], ["2nd Bty, 1571st", "Point", "strand"],
		["3rd Bty, 1571st", "Point", "belhar"], ["1st Bty, 886th", "Flak", "fact"], ["2nd Bty, 886th", "Flak", "gugu"],
		["3rd Bty, 886th", "Flak", "retreat"]]
	if skill > 0:
		red.append_array([["2nd Btn, 1537th", "Long", "eerste"], ["4th Bty, 1571st", "Point", "young"]])
	if skill > 1:
		red.append_array([["4th Bty, 1721st", "Medium", "kraai"], ["5th Bty, 1571st", "Point", "fact"], ["4th Bty, 886th", "Flak", "muizenberg"]])
	return [blue, red]


func strips(code: String) -> Array:
	return _fields.filter(func(field: Dictionary) -> bool: return field.code == code)[0].strips
