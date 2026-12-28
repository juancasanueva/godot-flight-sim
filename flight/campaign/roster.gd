extends RefCounted
## Who fights: aircraft, ground units and missile batteries of both sides, what they can
## do in the abstract war. Who stands where on the first morning is in theatres/.
const Theatre := preload("res://flight/campaign/theatre.gd")
const Aircraft := preload("res://flight/airframe/aircraft.gd")

const Task := Theatre.Plan.Task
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
	"Gripen": [.85, .7, .6, .1], "Mirage": [.85, .75, .0, 0.0], "Flanker": [.95, .8, .6, 0.0], "Fulcrum": [.7, .6, .4, 0.0],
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
	"Hangar": "Hangar", "Power": "Substation"}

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


## Fresh units that arrive as the war goes on.
const RESERVES := [
	[["1-161st Infantry", "Rifle"], ["1-303rd Cavalry", "Tank"], ["2-162nd Infantry", "Rifle"], ["1-82nd Cavalry", "Tank"],
		["1-206th Field Artillery", "Guns"], ["1-221st Cavalry", "Tank"], ["1-294th Infantry", "Rifle"], ["1-163rd Cavalry", "Tank"]],
	[["155th Naval Infantry", "Rifle"], ["59th Guards Tank", "Tank"], ["57th Motor Rifle", "Rifle"], ["218th Tank", "Tank"],
		["305th Artillery", "Guns"], ["60th Motor Rifle", "Rifle"], ["39th Motor Rifle", "Rifle"], ["5th Guards Tank", "Tank"],
		["64th Motor Rifle", "Rifle"], ["70th Motor Rifle", "Rifle"]]]
const RESERVE_PAUSE := [[9.0, 13.0], [9.0, 10.0], [9.0, 7.5]] # Hours between them, by skill: ours, theirs.


const KNOTS := 7.0 # Metres per second of the warships.


## Weapons by task: anti-aircraft and against the ground, as the tasking order prints them.
static func stores(type: String, task: int, side: int) -> Array:
	if type in ["E-2D", "KC-135", "A-50"]:
		return []
	var heavy := {Task.SEAD: ["AGM-88", 4], Task.STRIKE: ["GBU-24", 4], Task.OCA: ["GBU-24", 4], Task.CAS: ["AGM-65", 6],
		Task.INTERDICT: ["AGM-65", 6], Task.SHIPS: ["AGM-65", 6]}
	if side == Theatre.RED:
		heavy = {Task.SEAD: ["Kh-31P", 2], Task.STRIKE: ["KAB-500", 4], Task.OCA: ["KAB-500", 4], Task.CAS: ["Kh-29", 4],
			Task.INTERDICT: ["Kh-29", 4], Task.SHIPS: ["Kh-31A", 2]}
	var each := 4 if task in FIGHTERS else 2
	var list := Aircraft.missiles(type).map(func(missile: String) -> Array: return [missile, each])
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
	return values[0]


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
