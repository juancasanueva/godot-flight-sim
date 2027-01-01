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
const WarthogStores := preload("res://flight/airframe/warthog_stores.gd")
const Stroke := preload("res://flight/gunnery/stroke.gd")
const Rows := preload("res://flight/cockpit/viper_pages/stores.gd")
## Pages that draw what hangs from the jet.
const PAGES := {
	"Falcon": [Rows], "Barak": [Rows],
	"Hornet": [preload("res://flight/cockpit/hornet_pages/racks.gd")],
	"Strike": [preload("res://flight/cockpit/strike_pages/arms.gd")],
	"Eagle": [preload("res://flight/cockpit/strike_pages/arms.gd")],
	"Raptor": [preload("res://flight/cockpit/raptor_pages/stores.gd")],
	"Widow": [preload("res://flight/cockpit/widow_pages/bays.gd")],
	"Typhoon": [preload("res://flight/cockpit/typhoon_pages/stores.gd")],
	"Gripen": [preload("res://flight/cockpit/gripen_pages/stores.gd"), preload("res://flight/cockpit/gripen_pages/flight.gd")],
	"Lightning": [preload("res://flight/cockpit/lightning_pages/airframe.gd"), preload("res://flight/cockpit/lightning_strip.gd")],
	"Warthog": [preload("res://flight/cockpit/warthog_pages/dsms.gd")],
	"Flanker": [preload("res://flight/cockpit/flanker_pages/plant.gd")],
	"Fulcrum": [preload("res://flight/cockpit/fulcrum_pages/ekran.gd")],
	"Felon": [preload("res://flight/cockpit/felon_pages/arms.gd"), preload("res://flight/cockpit/felon_pages/plant.gd"), FelonSide]}
var failed := false


## Notes what a page writes, and the lines of each drawing with their colour.
class Recorder extends Stroke:
	var words := PackedStringArray()
	var marks := []

	func text(_p: Vector2, written: String, _height: float, _align := 0.0) -> void:
		words.append(written)

	func flush(_canvas: CanvasItem, ink: Color, _scale: float, _thickness := 1.6) -> void:
		marks.append([_lines.size(), ink])
		_lines.clear()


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
		await check_stores(id, dash)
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
		var displays := ["LargeDisplay"] if id in ["Eagle", "Lightning"] else ["WideDisplay", "UpperDisplay", "SideDisplay"] if id == "Felon" else ["VerticalDisplay", "HorizontalDisplay"] if id == "Tomcat" else ["Repeater", "Ekran"] if id == "Fulcrum" else ["RadarScope", "WarningScope"] if id == "Kurnass" else ["RadarDisplay", "WarningScope"] if id == "Mirage" else ["RadarScope"] if id in ["Flagon", "Fishbed"] else ["LeftDisplay", "RightDisplay", "CentreDisplay"] if id == "Widow" else ["LeftDisplay", "RightDisplay", "LevelDisplay", "TouchPanel"] if id == "Rafale" else ["LeftDisplay", "RightDisplay"]
		for part in ["Panel", "Consoles", "Seat", "Canopy", "Helmet" if id == "Lightning" else "CombinerHUD"] + displays:
			check(dash.has_node(part), id + ": cockpit assembly, " + part)
		var bow: MeshInstance3D = dash.get_node("Canopy")
		# Those of the F-4E, the Mirage 2000, the YF-23 and the MiG-21bis are lower.
		check(bow.get_aabb().end.y > ({"Kurnass": .13, "Mirage": .11, "Widow": .11, "Fishbed": .11}.get(id, .2)), id + ": canopy bow above the eye")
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


# The bombs and missiles of the campaign have a place and a word on the pages, as the Maverick has.
func check_stores(id: String, dash: Node3D) -> void:
	var see = dash.picture
	see.weapons = load_up("AGM65", false) # The displays of the jet draw them as well.
	if id == "Tomcat":
		var flags := {}
		for code in ["AGM65", "GBU24", "AGM88"]:
			see.weapons = load_up(code, true)
			flags[code] = range(8).map(func(i: int) -> int: return dash.faces.flag(i))
		check(flags.AGM65.slice(2, 6) == [1, 1, 1, 1] and flags.GBU24 == flags.AGM65 and flags.AGM88 == flags.AGM65, "Tomcat: flags of the stations %s" % flags)
	var canvas := Control.new()
	root.add_child(canvas)
	for page: GDScript in PAGES.get(id, []):
		for selected: bool in [false, true]:
			var notes := {}
			canvas.draw.connect(func() -> void:
				for code in ["AGM65", "GBU24", "AGM88"]:
					see.weapons = load_up(code, selected)
					notes[code] = sketch(page, canvas, see), CONNECT_ONE_SHOT)
			canvas.queue_redraw()
			await process_frame
			await process_frame
			check(notes.size() == 3, "%s: drawn" % id)
			for code: String in ["GBU24", "AGM88"]:
				if notes.size() < 3 or (id == "Warthog" and code == "AGM88"): # Has no station of its own there.
					continue
				var label := "%s, %s with %s%s" % [id, page.resource_path.get_file(), code, " selected" if selected else ""]
				check(notes[code].marks == notes.AGM65.marks, label + ": drawn as the Maverick is")
				check(notes[code].words.size() == notes.AGM65.words.size(), label + ": as many words")
				for words: String in notes[code].words:
					check(not words.contains(code), label + ": the word " + words)
					for letter in words:
						check(letter == " " or Stroke.GLYPHS.has(letter), "%s: the letter %s of %s" % [label, letter, words])
	if PAGES.get(id, []).has(Rows):
		check(Rows.places("AGM65").size() == 2 and Rows.places("GBU24") == Rows.places("AGM65") and Rows.places("AGM88") == Rows.places("AGM65")
			and Rows.places("GUN").is_empty(), id + ": stations of the stores page")
	canvas.free()


func load_up(code: String, selected: bool) -> Array[Dictionary]:
	return [{"name": "GUN", "code": "GUN", "count": 500, "carried": true, "selected": false},
		{"name": "AIM-9X", "code": "AIM9X", "count": 2, "carried": true, "selected": false},
		{"name": "AIM-120", "code": "AIM120", "count": 2, "carried": true, "selected": not selected},
		{"name": Picture.NAMES.get(code, code), "code": code, "title": Picture.NAMES.get(code, code), "count": 4, "carried": true, "selected": selected}]


func sketch(page: GDScript, canvas: Control, see: Picture) -> Recorder:
	var pen := Recorder.new()
	var file := page.resource_path.get_file()
	if file == "lightning_strip.gd":
		var strip: Control = page.new()
		strip.see = see
		strip._pen = pen
		strip._weapons()
		strip.free()
	elif page.get_instance_base_type() == "Control": # The windows of the Russian jets.
		var window: Control = page.new()
		var layers := [window._chart, window._video, window._ink]
		window.see = see
		window._ink = canvas
		match file:
			"arms.gd": window._stores(pen)
			"side.gd": window._program(pen)
			"ekran.gd":
				window.page = window.STORES
				window._body(pen)
			_: window._weapons(pen)
		window.free()
		for layer: Control in layers:
			layer.free()
	elif file == "flight.gd":
		page._stores(canvas, pen, see)
	elif file == "airframe.gd":
		page.stores(canvas, pen, see, Vector2(512, 588))
	elif page == Rows or file == "dsms.gd":
		see.stations = PackedInt32Array([WarthogStores.SIDEWINDER, WarthogStores.PAVEWAY if see.weapons[-1].code == "GBU24" else WarthogStores.MAVERICK])
		page.draw(canvas, pen, see)
	else:
		page.show(canvas, pen, see)
	return pen
