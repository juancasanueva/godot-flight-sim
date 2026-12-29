extends SceneTree

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Picture := preload("res://flight/cockpit/viper_picture.gd")
const Sortie := preload("res://flight/campaign/sortie/sortie.gd")
const FlankerFaces := preload("res://flight/cockpit/flanker_faces.gd")
const Tactical := preload("res://flight/cockpit/flanker_pages/tactical.gd")
const FulcrumSight := preload("res://flight/cockpit/fulcrum_sight.gd")
const TomcatFaces := preload("res://flight/cockpit/tomcat_faces.gd")
const KurnassFaces := preload("res://flight/cockpit/kurnass_faces.gd")
const LightningSigns := preload("res://flight/cockpit/lightning_pages/signs.gd")
const FelonSide := preload("res://flight/cockpit/felon_pages/side.gd")
var failed := false

func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true

func _initialize() -> void:
	call_deferred("test")

func test() -> void:
	var cockpit = preload("res://flight/cockpit/interior.gd").new()
	root.add_child(cockpit)
	var atlas = cockpit.atlas
	var previous: Node3D
	for id in Aircraft.LABELS:
		cockpit.select_aircraft(id)
		var dash = cockpit.dashboard
		check(not is_instance_valid(previous) and not cockpit.standard.visible, id + ": previous cockpit retired")
		previous = dash
		check_modes(id, dash)
		if id in ["Falcon", "Barak", "Raptor"]:
			check(dash.name == id and dash.has_node("CombinerHUD"), id + ": live head-up display")
			if not dash.has_node("Consoles"):
				check(false, id + ": missing consoles")
				continue
			var consoles: MeshInstance3D = dash.get_node("Consoles")
			var span := consoles.get_aabb()
			check(span.position.x < -.45 and span.end.x > .45 and span.end.z > .25,
				id + ": full-depth Blender consoles on both sides")
			check(span.end.y < 0, id + ": no canopy bow above the eye")
			check(dash.has_node("Seat") and dash.has_node("Panel"), id + ": cockpit assembly")
			cockpit.select_aircraft(id)
			check(cockpit.dashboard == dash and cockpit.atlas == atlas, id + ": reuse cockpit")
			continue
		var displays := ["LargeDisplay"] if id in ["Eagle", "Lightning"] else ["WideDisplay", "UpperDisplay", "SideDisplay"] if id == "Felon" else ["VerticalDisplay", "HorizontalDisplay"] if id == "Tomcat" else ["Repeater", "Ekran"] if id == "Fulcrum" else ["RadarScope", "WarningScope"] if id == "Kurnass" else ["RadarDisplay", "WarningScope"] if id == "Mirage" else ["RadarScope"] if id == "Flagon" else ["LeftDisplay", "RightDisplay", "CentreDisplay"] if id == "Widow" else ["LeftDisplay", "RightDisplay", "LevelDisplay", "TouchPanel"] if id == "Rafale" else ["LeftDisplay", "RightDisplay"]
		for part in ["Panel", "Consoles", "Seat", "Canopy", "Helmet" if id == "Lightning" else "CombinerHUD"] + displays:
			check(dash.has_node(part), id + ": cockpit assembly, " + part)
		var bow: MeshInstance3D = dash.get_node("Canopy")
		# Those of the F-4E, the Mirage 2000 and the YF-23 are lower.
		check(bow.get_aabb().end.y > ({"Kurnass": .13, "Mirage": .11, "Widow": .11}.get(id, .2)), id + ": canopy bow above the eye")
		cockpit.select_aircraft(id)
		check(cockpit.dashboard == dash and cockpit.atlas == atlas, id + ": reuse cockpit")
	cockpit.select_aircraft("Plain")
	check(not is_instance_valid(previous) and cockpit.standard.visible and cockpit.switches.visible and cockpit.lights.visible,
		"A jet without a model has the common cockpit")
	cockpit.select_aircraft("Falcon")
	check(not cockpit.standard.visible and not cockpit.switches.visible and not cockpit.lights.visible, "And it leaves with that jet")
	await process_frame
	print("Cockpit kits: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


# The jet is in the mode of the weapon in the hand, also with those that only the campaign hands out.
func check_modes(id: String, dash: Node3D) -> void:
	var see = dash.picture
	see.panel = dash.faces.panel
	see.nav = see.panel.avionics
	see.nav.armed = true
	var kinds := {"GUN": false, "AIM-9X": false, "AIM-120": false}
	for title in Sortie.STORES:
		var code: String = Sortie.STORES[title].code
		kinds[Picture.NAMES.get(code, code)] = true
	check(kinds.size() == 6, "The weapons of the game: %s" % [kinds.keys()])
	for weapon: String in kinds:
		var ground: bool = kinds[weapon]
		var label := "%s with %s" % [id, weapon]
		see.weapon = weapon
		if dash.lamps.has("A/A"):
			check(dash._lit("A/A") == not ground and dash._lit("A/G") == ground, label + ": the lamps A/A and A/G")
		if dash.lamps.has("LASER ARMED"):
			check(dash._lit("LASER ARMED") == ground, label + ": the lamp LASER ARMED")
		match id:
			"Flanker":
				check((FlankerFaces.mode(see) == "ЗЕМЛЯ") == ground, label + ": the head-up display")
				for window in dash.displays.screens:
					for legend in window.legends():
						if legend[2] in ["AA", "AG"] and legend.size() > 4 and window is Tactical:
							check(legend[4] == ((legend[2] == "AG") == ground), label + ": the word " + legend[2])
			"Fulcrum": check((FulcrumSight.mode(see) == "ЗЕМЛЯ") == ground, label + ": the head-up display")
			"Tomcat": check(TomcatFaces.mode(see) == ("AG" if ground else "AA"), label + ": the head-up display")
			"Kurnass":
				check(KurnassFaces.mode(see) == ("A/G" if ground else "A/A"), label + ": the sight")
				check(dash._lit("LI ARM") == ground and dash._lit("GUN ARM") == (weapon == "GUN"), label + ": the lights of the stations")
			"Lightning": check(LightningSigns.mode(see) == ("AS1" if ground else "AA1"), label + ": the displays")
			"Felon": check(FelonSide.program(see) == ("A/S PROG1" if ground else "A/A PROG1"), label + ": the side display")
			"Raptor": check((dash.faces.upfront()[1] == "A/G MODE") == ground, label + ": the panel under the head-up display")
	see.weapon = ""
	see.nav.armed = false
