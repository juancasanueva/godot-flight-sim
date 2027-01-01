extends RefCounted
## Both the studio and flight use their own instance of the same exterior.

const Progress := preload("res://flight/progress.gd")
const LOCAL := "res://models/local/falcon.glb"
const HORNET := "res://models/local/hornet.glb"
const EAGLE := "res://models/local/eagle.glb"
const STRIKE := "res://models/local/strike.glb"
const TOMCAT := "res://models/local/tomcat.glb"
const FLANKER := "res://models/local/flanker.glb"
const BARAK := "res://models/local/barak.glb"
const FULCRUM := "res://models/local/fulcrum.glb"
const FLAGON := "res://models/local/flagon.glb"
const WARTHOG := "res://models/local/warthog.glb"
const RAPTOR := "res://models/local/raptor.glb"
const FELON := "res://models/local/felon.glb"
const LIGHTNING := "res://models/local/lightning.glb"
const WIDOW := "res://models/local/widow.glb"
const KURNASS := "res://models/local/kurnass.glb"
const TYPHOON := "res://models/local/typhoon.glb"
const MIRAGE := "res://models/local/mirage.glb"
const GRIPEN := "res://models/local/gripen.glb"
const RAFALE := "res://models/local/rafale.glb"
const FISHBED := "res://models/local/fishbed.glb"
const PATHS := {"Falcon": LOCAL, "Hornet": HORNET, "Eagle": EAGLE, "Strike": STRIKE,
	"Tomcat": TOMCAT, "Flanker": FLANKER, "Barak": BARAK, "Fulcrum": FULCRUM, "Flagon": FLAGON,
	"Warthog": WARTHOG, "Raptor": RAPTOR, "Felon": FELON, "Lightning": LIGHTNING, "Widow": WIDOW,
	"Kurnass": KURNASS, "Gripen": GRIPEN, "Typhoon": TYPHOON, "Mirage": MIRAGE, "Rafale": RAFALE,
	"Fishbed": FISHBED}
const NAMES := {"Falcon": "Fighting Falcon", "Hornet": "Super Hornet", "Eagle": "Eagle II", "Strike": "Strike Eagle",
	"Tomcat": "Tomcat", "Flanker": "Flanker", "Barak": "Barak II", "Fulcrum": "Fulcrum", "Flagon": "Flagon",
	"Warthog": "Thunderbolt II", "Raptor": "Raptor", "Felon": "Felon", "Lightning": "Lightning II",
	"Widow": "Black Widow II", "Kurnass": "Kurnass", "Gripen": "Gripen", "Typhoon": "Typhoon", "Mirage": "Mirage 2000",
	"Rafale": "Rafale", "Fishbed": "Fishbed"}
const LABELS := {"Falcon": "F-16", "Hornet": "F/A-18F", "Eagle": "F-15EX", "Strike": "F-15E",
	"Tomcat": "F-14", "Flanker": "Su-35", "Barak": "F-16C", "Fulcrum": "MiG-29", "Flagon": "Su-15TM",
	"Warthog": "A-10", "Raptor": "F-22", "Felon": "Su-57", "Lightning": "F-35", "Widow": "YF-23",
	"Kurnass": "F-4E", "Gripen": "JAS 39", "Typhoon": "EF-2000", "Mirage": "M-2000", "Rafale": "Rafale M",
	"Fishbed": "MiG-21bis"}
## Air-to-air missiles by the names of the jet: the heat seeker and the long one.
const MISSILES := {"Barak": ["AIM-9", "AIM-120"], "Typhoon": ["AIM-9", "AIM-120"], "Warthog": ["AIM-9M", "AIM-120"],
	"Tomcat": ["AIM-9", "AIM-54"], "Kurnass": ["AIM-9", "AIM-7"], "Mirage": ["Magic 2", "MICA"], "Rafale": ["MICA", "Meteor"],
	"Flanker": ["R-73", "R-77"], "Fulcrum": ["R-73", "R-27R"], "Felon": ["R-74M2", "R-77M"], "Flagon": ["R-60", "R-98"],
	"Fishbed": ["R-60M", "R-3R"]}
const LEGS := ["Nose", "Port", "Starboard"]
const GEAR_PARTS := ["Gear", "Wheel", "Door"]

# Retain only the shared meshes and their pivots, not a second airframe.
static var _strike_gear := {}


static func missiles(model: String) -> Array:
	return MISSILES.get(model, ["AIM-9X", "AIM-120"])


static func available() -> Array[String]:
	var choices: Array[String] = ["Falcon"]
	for prefix in PATHS:
		if prefix != "Falcon" and ResourceLoader.exists(PATHS[prefix]):
			choices.append(prefix)
	return choices


static func create(prefix := "Falcon") -> Node3D:
	if ResourceLoader.exists(PATHS[prefix]):
		var model := _load_rig(PATHS[prefix], prefix)
		if model:
			if prefix == "Strike" and _strike_gear.is_empty():
				_remember_gear(model)
			elif prefix == "Eagle" and ResourceLoader.exists(STRIKE):
				_fit_strike_gear(model)
			elif prefix == "Barak" and ResourceLoader.exists(LOCAL):
				_fit_falcon_gear(model)
			elif prefix in ["Flanker", "Fulcrum"]:
				preload("res://flight/airframe/flanker_stores.gd").fit(model)
			elif prefix == "Typhoon":
				preload("res://flight/airframe/typhoon_stores.gd").fit(model)
			elif prefix == "Gripen":
				preload("res://flight/airframe/gripen_stores.gd").fit(model)
			elif prefix == "Mirage":
				preload("res://flight/airframe/mirage_stores.gd").fit(model)
			elif prefix == "Rafale":
				preload("res://flight/airframe/rafale_stores.gd").fit(model)
			elif prefix == "Fishbed":
				preload("res://flight/airframe/fishbed_stores.gd").fit(model)
			elif prefix == "Warthog":
				preload("res://flight/airframe/warthog_stores.gd").fit(model)
			return model
	if prefix != "Falcon":
		return create()
	return (load("res://models/jet.glb") as PackedScene).instantiate()


static func _fit_falcon_gear(barak: Node3D) -> void:
	var falcon := _load_rig(LOCAL, "Falcon")
	if not falcon:
		return
	# Both F-16s share a floor and origin. Transfer the complete branches from
	# a fresh instance so the nose-door lamps travel with their hinge.
	for leg in LEGS:
		for suffix in GEAR_PARTS:
			var path := NodePath(leg + suffix)
			barak.get_node(path).free()
			var part := falcon.get_node(path)
			part.owner = null
			part.reparent(barak, false)
	falcon.free()


static func _remember_gear(strike: Node3D) -> void:
	for leg in LEGS:
		for suffix in GEAR_PARTS:
			var part := strike.get_node(leg + suffix) as MeshInstance3D
			_strike_gear[part.name] = [part.mesh, part.transform]


static func _fit_strike_gear(eagle: Node3D) -> void:
	if _strike_gear.is_empty():
		var strike := _load_rig(STRIKE, "Strike")
		if not strike:
			return
		_remember_gear(strike)
		strike.free()
	# Both Eagles use the same scale and floor. Keep the nodes independent
	# so the hangar can lower its gear without changing the flying aircraft.
	for key in _strike_gear:
		var part := eagle.get_node(NodePath(key)) as MeshInstance3D
		part.mesh = _strike_gear[key][0]
		part.transform = _strike_gear[key][1]


static func _load_rig(path: String, prefix: String) -> Node3D:
	var scene := Progress.read(path) as PackedScene
	if scene:
		var model := scene.instantiate() as Node3D
		if _compatible(model, prefix):
			return model
		model.free()
	push_warning("Incompatible local %s rig; using fallback" % prefix)
	return null


static func _compatible(model: Node3D, prefix: String) -> bool:
	var parts := [prefix + "Body", prefix + "Canopy", "Pilot", "Helmet"]
	if prefix == "Barak":
		parts.append_array(["BarakDeck", "BarakTip", "BarakOuter", "BarakTanks", "BarakCenter"])
	if prefix == "Fulcrum":
		parts.append_array(["FulcrumDeck", "FulcrumRails", "FulcrumHud", "FulcrumLenses"])
	if prefix == "Flagon":
		parts.append_array(["FlagonRadome", "FlagonDeck", "FlagonFrame", "FlagonMissiles", "FlagonGunPods"])
	if prefix == "Felon":
		parts.append_array(["FelonWindscreen", "FelonTailLens"])
	if prefix == "Kurnass":
		parts.append_array(["KurnassWindscreen", "KurnassRearCanopy", "KurnassRearFrame",
			"KurnassGBU15", "KurnassGBU24", "KurnassWalleye", "KurnassOuterWalleye", "KurnassOuterPylons"])
	if prefix == "Mirage":
		parts.append_array(["MiragePortElevon", "MirageStarboardElevon", "MirageRudder"])
	if prefix == "Rafale":
		for suffix in ["PortCanard", "StarboardCanard", "PortElevon", "StarboardElevon", "Rudder", "Hook",
				"RearGlass", "NoseCover", "PortCover", "StarboardCover"]:
			parts.append(prefix + suffix)
	if prefix == "Typhoon":
		for suffix in ["PortCanard", "StarboardCanard", "PortElevon", "StarboardElevon", "Rudder", "Brake"]:
			parts.append(prefix + suffix)
	if prefix == "Fishbed":
		for suffix in ["Rudder", "PortAileron", "StarboardAileron", "PortFlap", "StarboardFlap", "PortStabilator", "StarboardStabilator",
				"PortFrontBrake", "StarboardFrontBrake", "BellyBrake", "Wells", "Deck", "Frame"]:
			parts.append(prefix + suffix)
		for name in ["NoseDoorPort", "NoseRam", "PortRam", "PortDoorRam", "StarboardRam", "StarboardDoorRam"]:
			parts.append(name)
	if prefix in ["Widow", "Gripen", "Typhoon", "Mirage", "Rafale", "Fishbed"]:
		parts.append(prefix + "Windscreen")
	if prefix in ["Warthog", "Raptor", "Felon", "Lightning", "Widow", "Kurnass", "Gripen", "Typhoon", "Mirage", "Rafale"]:
		parts.append_array([prefix + "Deck", prefix + "Frame", prefix + "Closed"])
	if prefix in ["Falcon", "Hornet", "Flanker", "Fulcrum", "Flagon"]:
		parts.append(prefix + "Closed")
	if prefix in ["Hornet", "Eagle", "Strike", "Tomcat", "Kurnass"]:
		parts.append_array(["RearPilot", "RearHelmet"])
	for part in parts:
		if not model.get_node_or_null(part) is MeshInstance3D:
			return false
	for leg in LEGS:
		for part in GEAR_PARTS:
			# The wheels of the MiG-21 hang from the pistons of its legs.
			var place: Node = model.find_child(leg + part, true, false) if prefix == "Fishbed" else model.get_node_or_null(leg + part)
			if not place is MeshInstance3D:
				return false
	return true
