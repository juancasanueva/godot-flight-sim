extends SceneTree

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
