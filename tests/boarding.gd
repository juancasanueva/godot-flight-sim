extends SceneTree

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const BOARDING := "res://flight/director/boarding.gd"

var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func _initialize() -> void:
	call_deferred("_test")


func _test() -> void:
	if not ResourceLoader.exists(BOARDING):
		push_error("Missing animated boarding ladder and wheel chocks")
		quit(1)
		return
	var kit = load(BOARDING).new()
	root.add_child(kit)
	var choices := Aircraft.available()
	choices.append("Bundled")
	for model in choices:
		var jet := Aircraft.create(model) if model != "Bundled" else preload("res://models/jet.glb").instantiate()
		root.add_child(jet)
		var effects := preload("res://flight/effects.gd").new()
		jet.add_child(effects)
		var trim := effects.trim
		trim.extension = 1.0
		trim.update(1, true, 0, false)
		if model == "Eagle":
			var lift := preload("res://flight/director/hangar.gd").EAGLE_LIFT
			jet.position.y += lift
			trim.gear.position.y -= lift
		kit.fit(trim)
		kit.pose(1.0)
		var ladder: MeshInstance3D = kit.ladder
		var deployed := ladder.transform
		var bounds := ladder.global_transform * ladder.get_aabb()
		var approach: float = trim.helmet.global_position.z
		if model == "Typhoon":
			var canard := jet.get_node("TyphoonBody/PortCanard") as MeshInstance3D
			check(bounds.position.z > (canard.global_transform * canard.get_aabb()).end.z,
				"Typhoon ladder clears the canard")
			approach += .42
		check(ladder.is_visible_in_tree() and absf(bounds.position.y + 2) < .005
			and bounds.end.y > trim.pilot.global_position.y and bounds.end.x < -.35
			and absf(bounds.get_center().z - approach) < .2,
			model + ": port ladder must reach from the floor to cockpit height")
		var rail_above_seat := .259 if model in ["Hornet", "Eagle", "Strike"] else .319
		check(absf(bounds.end.y - trim.pilot.global_position.y - rail_above_seat) < .005,
			model + ": grab rails match the aircraft's boarding height")
		var chocks: Node3D = kit.chocks
		check(chocks.get_child_count() == 6, model + ": replace all three pairs")
		var stops := {}
		for leg in trim.gear.get_children():
			var tire: AABB = leg.wheel.global_transform * leg.wheel.get_aabb()
			for side: int in [-1, 1]:
				var wedge: MeshInstance3D = chocks.get_child(stops.size())
				var box := wedge.global_transform * wedge.get_aabb()
				var center := tire.get_center()
				var dz := (box.get_center().z - center.z) * side
				var slope := box.size.z / (2 * box.size.y)
				var gap := (dz - box.size.z / 2 + slope * (center.y + 2)) / sqrt(1 + slope * slope)
				check(wedge.is_visible_in_tree() and absf(box.position.y + 2) < .002
					and box.position.x < tire.position.x and box.end.x > tire.end.x
					and absf(gap - tire.size.y / 2) < .005, model + ": chocks touch both sides of " + leg.name)
				stops[wedge] = wedge.position
		kit.pose(.5)
		check(ladder.is_visible_in_tree() and ladder.rotation.z > .1
			and ladder.position.x < deployed.origin.x, model + ": ladder folds clear")
		for wedge in stops:
			check(wedge.is_visible_in_tree() and absf(wedge.position.z - stops[wedge].z) > .1,
				model + ": pull wedges off tires before stowing")
		kit.pose(0.0)
		check(not ladder.is_visible_in_tree() and not chocks.is_visible_in_tree(), model + ": clear for startup")
		kit.pose(1.0)
		check(ladder.transform.is_equal_approx(deployed), model + ": ladder returns to its feet")
		for wedge in stops:
			check(wedge.position.is_equal_approx(stops[wedge]), model + ": reseat chocks")
		jet.free()
	print("Boarding: ", choices, " FAILED" if failed else " OK")
	quit(1 if failed else 0)
