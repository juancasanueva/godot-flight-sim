extends RefCounted
## Who fights: aircraft, ground units and missile batteries of both sides, what they can
## do in the abstract war, and the order of battle of the first morning.
const Theatre := preload("res://flight/campaign/theatre.gd")
const Aircraft := preload("res://flight/airframe/aircraft.gd")

enum Task { CAP, SWEEP, ESCORT, SEAD, STRIKE, OCA, CAS, INTERDICT, SHIPS, RECON, INTERCEPT, AWACS, TANKER }
const TASKS := ["CAP", "SWEEP", "ESCORT", "SEAD", "STRIKE", "OCA", "CAS", "INTERDICT", "SHIPS", "RECON", "INTERCEPT", "AWACS", "TANKER"]
const TASK_TITLES := ["Combat air patrol", "Fighter sweep", "Escort", "Suppression of air defences", "Strike",
	"Airfield attack", "Close air support", "Interdiction", "Attack on ships", "Reconnaissance", "Interception",
	"Airborne early warning", "Air refuelling"]
## What a package is for, in the tasking order.
const PURPOSE := ["Patrol over %s", "Sweep towards %s", "Escort to %s", "Silence %s", "Strike on %s", "Close %s", "Support against %s",
	"Stop %s", "Attack on %s", "Pictures of %s", "Interception near %s", "Radar watch from %s", "Tanker over %s"]
const FIGHTERS := [Task.CAP, Task.SWEEP, Task.ESCORT, Task.INTERCEPT] ## Tasks against aircraft.
const SUPPORT := [Task.AWACS, Task.TANKER]

## Skill against aircraft and against the ground, on radars, how hard it is to see.
const JETS := {
	"Falcon": [.75, .75, .9, 0.0], "Hornet": [.8, .85, .9, 0.0], "Eagle": [1.0, .7, .5, 0.0], "Strike": [.8, 1.0, .5, 0.0],
	"Tomcat": [.85, .6, .3, 0.0], "Warthog": [.15, 1.0, .3, 0.0], "Raptor": [1.35, .5, .4, .75], "Lightning": [.95, .9, 1.0, .7],
	"Widow": [1.3, .5, .4, .75], "Kurnass": [.55, .8, .8, 0.0], "Barak": [.8, .8, .8, 0.0], "Typhoon": [1.05, .75, .5, .15],
	"Gripen": [.85, .7, .6, .1], "Mirage": [.6, .0, .0, 0.0], "Flanker": [.95, .8, .6, 0.0], "Fulcrum": [.7, .6, .4, 0.0],
	"Felon": [1.2, .7, .6, .6], "Flagon": [.45, .3, .1, 0.0],
	"E-2D": [0.0, 0.0, 0.0, 0.0], "KC-135": [0.0, 0.0, 0.0, 0.0], "A-50": [0.0, 0.0, 0.0, 0.0],
}
const CRUISE := 215.0 # Metres per second of every flight on its way.

## Vehicles, strength in attack and defence, metres per second on the road.
const TROOPS := {
	"Tank": {title = "tank battalion", vehicles = [["Tank", 10], ["Carrier", 3], ["SupplyTruck", 1]], attack = 1.3, defend = 1.05, pace = 4.2},
	"Rifle": {title = "rifle battalion", vehicles = [["Carrier", 7], ["Transport", 4], ["Tank", 2], ["SupplyTruck", 1]], attack = 1.0, defend = 1.25, pace = 4.6},
	"Guns": {title = "artillery battalion", vehicles = [["Howitzer", 6], ["Rockets", 4], ["SupplyTruck", 2], ["FuelTruck", 1]], attack = .3, defend = .45, pace = 3.8},
}
const FULL := {"Tank": 14, "Rifle": 14, "Guns": 13}

## Reach in metres, lowest height in metres above the ground, missiles a battery holds,
## chance per tick to hit a jet of a flight in the open, vehicles.
const DEFENCES := {
	"Long": {title = "S-400", reach = 14000.0, floor = 90.0, rounds = 16, hit = .015, radar = "LongRadar",
		vehicles = [["LongRadar", 1], ["LongLauncher", 4], ["CommandPost", 1], ["PointDefence", 1]]},
	"Medium": {title = "Buk-M2", reach = 8000.0, floor = 45.0, rounds = 16, hit = .016, radar = "MediumLauncher",
		vehicles = [["MediumLauncher", 4], ["CommandPost", 1]]},
	"Point": {title = "Pantsir-S1", reach = 4600.0, floor = 15.0, rounds = 24, hit = .015, radar = "PointDefence",
		vehicles = [["PointDefence", 3], ["SupplyTruck", 1]]},
	"Flak": {title = "ZSU-23-4", reach = 2300.0, floor = 0.0, rounds = 60, hit = .014, radar = "Flak", vehicles = [["Flak", 4]]},
	"Fleet": {title = "Warship", reach = 9000.0, floor = 25.0, rounds = 32, hit = .016, radar = "Warship", vehicles = [["Warship", 3]]},
	"Patriot": {title = "Patriot", reach = 14000.0, floor = 90.0, rounds = 16, hit = .015, radar = "PatriotRadar",
		vehicles = [["PatriotRadar", 1], ["PatriotLauncher", 4], ["CargoTruck", 1]]},
	"Avenger": {title = "Avenger", reach = 3800.0, floor = 15.0, rounds = 24, hit = .016, radar = "Avenger",
		vehicles = [["Avenger", 4], ["Humvee", 1]]},
}
## The defenders' own vehicles in place of the names above.
const BLUE_VEHICLES := {"Tank": "Abrams", "Carrier": "Bradley", "Transport": "Humvee", "Howitzer": "Paladin", "Rockets": "Paladin",
	"SupplyTruck": "CargoTruck", "FuelTruck": "CargoTruck"}
const VEHICLE_TITLES := {"Tank": "T-90", "Carrier": "BMP-3", "Transport": "BTR-80", "Howitzer": "2S19", "Rockets": "BM-21",
	"SupplyTruck": "Truck", "FuelTruck": "Fuel truck", "LongLauncher": "S-400", "LongRadar": "S-400 radar", "CommandPost": "Command post",
	"MediumLauncher": "Buk-M2", "PointDefence": "Pantsir", "Flak": "ZSU-23-4", "Warship": "Warship", "Abrams": "M1A2", "Bradley": "M2A3",
	"Humvee": "Humvee", "Paladin": "M109", "CargoTruck": "Truck", "PatriotRadar": "Patriot radar", "PatriotLauncher": "Patriot",
	"Avenger": "Avenger", "Runway": "Runway", "Shelter": "Aircraft shelter", "FuelTank": "Fuel tank", "Bunker": "Ammunition bunker",
	"Tower": "Control tower", "SiteRadar": "Search radar", "Command": "Command bunker", "Tents": "Camp", "Depot": "Supply depot",
	"Hangar": "Hangar", "Power": "Transformers"}

## Names that keep their capitals within a sentence.
const NAMED := ["Tank", "Carrier", "Transport", "Howitzer", "Rockets", "LongLauncher", "LongRadar", "MediumLauncher", "PointDefence", "Flak",
	"Abrams", "Bradley", "Humvee", "Paladin", "PatriotRadar", "PatriotLauncher", "Avenger"]

const CALLSIGNS := [
	["Badger", "Jackal", "Talon", "Python", "Anvil", "Pike", "Falcon", "Rogue", "Hammer", "Havoc", "Viper", "Lancer", "Raven",
		"Cobalt", "Dagger", "Hornet", "Mustang", "Nickel", "Outlaw", "Saber", "Tiger", "Uzi", "Venom", "Warden", "Dodge", "Knife"],
	["Almaz", "Berkut", "Vympel", "Granit", "Delfin", "Zenit", "Kedr", "Lotos", "Molot", "Neva", "Orion", "Prizma", "Rubin",
		"Sokol", "Taiga", "Uragan", "Fakel", "Tsiklon", "Shtorm", "Yantar"]]
const SUPPORT_CALLS := {Task.AWACS: ["Magic", "Mainstay"], Task.TANKER: ["Texaco", "Bakinets"]}

const SKILLS := ["Recruit", "Veteran", "Ace"]
const SKILL_NOTES := ["The invasion is thin and its pilots are green.", "An even war. What you do decides it.",
	"Fresh regiments, the best pilots and more missiles."]

const NUMBERS := ["1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th", "9th", "10th", "11th", "12th"]


## Squadrons: title, aircraft, base, jets. The player's own comes on top.
static func squadrons(skill: int) -> Array:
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


## Ground units: title, kind, place.
static func battalions(skill: int) -> Array:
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


## Fresh units that arrive as the war goes on.
const RESERVES := [
	[["1-161st Infantry", "Rifle"], ["1-303rd Cavalry", "Tank"], ["2-162nd Infantry", "Rifle"], ["1-82nd Cavalry", "Tank"],
		["1-206th Field Artillery", "Guns"], ["1-221st Cavalry", "Tank"], ["1-294th Infantry", "Rifle"], ["1-163rd Cavalry", "Tank"]],
	[["155th Naval Infantry", "Rifle"], ["59th Guards Tank", "Tank"], ["57th Motor Rifle", "Rifle"], ["218th Tank", "Tank"],
		["305th Artillery", "Guns"], ["60th Motor Rifle", "Rifle"], ["39th Motor Rifle", "Rifle"], ["5th Guards Tank", "Tank"],
		["64th Motor Rifle", "Rifle"], ["70th Motor Rifle", "Rifle"]]]
const RESERVE_PAUSE := [[9.0, 13.0], [9.0, 10.0], [9.0, 7.5]] # Hours between them, by skill: ours, theirs.


## Batteries: title, kind, place.
static func batteries(skill: int) -> Array:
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


## Warships: title and the round they sail.
const FLEETS := [["Landing group", [Vector2(-6900, 27500), Vector2(-7900, 30500), Vector2(-7100, 33000), Vector2(-8600, 30200)]],
	["Surface group", [Vector2(-8300, 15500), Vector2(-7600, 19500), Vector2(-8900, 22500), Vector2(-9100, 18000)]]]
const KNOTS := 7.0 # Metres per second.


## Weapons by task: anti-aircraft and against the ground, as the tasking order prints them.
static func stores(type: String, task: int, side: int) -> Array:
	var short := "AIM-9X"
	var long := "AIM-120"
	if side == Theatre.RED or type in ["Flanker", "Fulcrum", "Felon", "Flagon"]:
		short = "R-73"
		long = "R-77"
	elif type in ["Typhoon"]:
		short = "ASRAAM"
		long = "Meteor"
	elif type == "Gripen":
		short = "IRIS-T"
		long = "Meteor"
	elif type == "Mirage":
		return [["Camera pod", 1]]
	if type in ["E-2D", "KC-135", "A-50"]:
		return []
	var heavy := {Task.SEAD: ["AGM-88", 4], Task.STRIKE: ["GBU-24", 4], Task.OCA: ["GBU-24", 4], Task.CAS: ["AGM-65", 6],
		Task.INTERDICT: ["AGM-65", 6], Task.SHIPS: ["AGM-65", 6]}
	if side == Theatre.RED:
		heavy = {Task.SEAD: ["Kh-31P", 2], Task.STRIKE: ["KAB-500", 4], Task.OCA: ["KAB-500", 4], Task.CAS: ["Kh-29", 4],
			Task.INTERDICT: ["Kh-29", 4], Task.SHIPS: ["Kh-31A", 2]}
	var list := [[short, 4], [long, 4]] if task in FIGHTERS else [[short, 2], [long, 2]]
	if heavy.has(task):
		list.append(heavy[task])
	elif task == Task.RECON:
		list.append(["Camera pod", 1])
	return list


static func label(type: String) -> String:
	return Aircraft.LABELS.get(type, type)


## What a jet of this type is worth on a task, 0 when it cannot fly it.
static func fitness(type: String, task: int) -> float:
	var values: Array = JETS[type]
	match task:
		Task.AWACS: return 1.0 if type in ["E-2D", "A-50"] else 0.0
		Task.TANKER: return 1.0 if type == "KC-135" else 0.0
		Task.RECON: return 0.0 if values[0] == 0 else (1.2 if type == "Mirage" else .3 + .5 * values[0])
		Task.SEAD: return values[2]
		Task.STRIKE, Task.OCA, Task.CAS, Task.INTERDICT, Task.SHIPS: return values[1]
	return values[0] if type != "Mirage" else 0.0


## The vehicles of a unit, one name each, in the colours of its side.
static func muster(list: Array, side: int) -> PackedStringArray:
	var out := PackedStringArray()
	for entry in list:
		var model: String = entry[0]
		if side == Theatre.BLUE:
			model = BLUE_VEHICLES.get(model, model)
		for i in entry[1]:
			out.append(model)
	return out
