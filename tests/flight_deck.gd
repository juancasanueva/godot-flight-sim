extends SceneTree

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Deck := preload("res://flight/deck.gd")
const Ship := preload("res://scenery/carrier.gd")
var failed := false

func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true

func _initialize() -> void:
	for local in [false,true]:
		if local and not ResourceLoader.exists(Deck.ENTERPRISE):
			continue
		var deck := Deck.new(local)
		var ship := Ship.new()
		ship.setup(deck)
		var plane := preload("res://flight/motion.gd").new()
		deck.start(plane,false)
		ship.advance(deck,plane.position,0)
		check(ship.deflector.basis.y.z < -.5, "blast shield raised")
		for lift in ship.lifts:
			var platform := lift as MeshInstance3D
			check(platform.get_aabb().size.z >= 20 and platform.get_child_count() == 1, "loaded elevator")
		check(ship.position == Vector3(-7800, 0, 3500), "carrier remains on station")
		check(ship.jets.size() == 8, "eight parked jets including both elevators")
		for jet in ship.jets:
			if ResourceLoader.exists(Aircraft.HORNET):
				check_hornet(jet, ship, deck)
			else:
				check(jet is MeshInstance3D and jet.mesh != null, "bundled jet without local Hornet")
		for person in ship.crew:
			var feet := person.position.y + (person as MeshInstance3D).get_aabb().position.y
			check(absf(feet - Deck.DECK) < 0.1, "crew must stand on the deck")
			check(person.get_node("LeftArm").get_surface_override_material(0) != null, "crew jersey")
		deck.start(plane,true)
		var stretched := false
		for i in 2100:
			var old := plane.position
			if not deck.drive(plane,1.0/60,Vector3.ZERO,-1):
				plane.step(1.0/60,Vector3.ZERO,-1)
			deck.contact(plane,old)
			if deck.arresting or deck.landed:
				ship.advance(deck,plane.position,1.0/60)
				stretched = stretched or ship.cables[2].scale.z > 65
		check(stretched and ship.cables[2].scale.z < 15, "wire pays out and retracts")
		ship.free()
	quit(1 if failed else 0)

func check_hornet(jet: Node3D, ship: Node3D, deck: Deck) -> void:
	var body := jet.get_node_or_null("HornetBody") as MeshInstance3D
	check(body != null, "parked F/A-18F uses the local flight model")
	if not body:
		return
	var paint := body.get_active_material(0) as ShaderMaterial
	check(paint != null and paint.get_shader_parameter("fold") > 1.5, "folded wings")
	for part in ["Pilot", "Helmet", "RearPilot", "RearHelmet", "HornetClosed"]:
		check(not jet.get_node(part).visible, "parked jet hides " + part)
	for leg in Aircraft.LEGS:
		var wheel := jet.get_node(leg + "Wheel") as MeshInstance3D
		var bounds := jet.transform * wheel.transform * wheel.get_aabb()
		var level := Deck.DECK if jet.get_parent() == ship else 0.0
		check(wheel.visible and absf(bounds.position.y - level) < .002, "tire rests on parking surface")
		if jet.get_parent() == ship:
			var axle := bounds.get_center()
			axle.y = Deck.FLOOR
			check(deck.on_deck(ship.position + axle), "wheel on deck at %s" % axle)
