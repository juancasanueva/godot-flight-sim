extends SceneTree

const World := preload("res://flight/gunnery/world.gd")
const Field := preload("res://scenery/airport/field.gd")
const Deck := preload("res://flight/deck.gd")

var failed := false


class Ridge extends Node3D:
	func height_at(x: float, _z: float) -> float:
		return maxf(0, 10 - absf(x - 400))


class Scene extends Node:
	var bay := Ridge.new()
	var obstacles := preload("res://flight/obstacles.gd").new()
	var deck := Deck.new()
	var bridge := preload("res://models/gate.glb").instantiate()
	var coast := preload("res://scenery/waterfront/coast.gd").new()

	func _init() -> void:
		add_child(bay)
		add_child(bridge)
		add_child(coast)
		bridge.rotation.y = 0.1


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func expect(game: Scene, a: Vector3, b: Vector3, kind: String, p: Vector3, n: Vector3) -> void:
	var hit := World.trace(game, a, b)
	check(hit.get("surface") == kind and hit.position.distance_to(p) < .02
			and absf(hit.fraction - a.distance_to(p)/a.distance_to(b)) < .001
			and hit.normal.distance_to(n.normalized()) < .01, "%s at %s: %s" % [kind, p, hit])


func _initialize() -> void:
	var game := Scene.new()
	var sea := Vector3(500, 0, 200)
	expect(game, sea + Vector3.UP*9, sea + Vector3.DOWN*21, "water", sea, Vector3.UP)
	# Both endpoints clear the ridge; the first of two crossings wins.
	expect(game, Vector3(350,5,0), Vector3(460,5,0), "ground", Vector3(395,5,0), Vector3(-1,1,0))
	# Both adjacent two-metre samples clear the peak. Also graze it off-centre in reverse.
	expect(game, Vector3(391,9.5,0), Vector3(409,9.5,0), "ground", Vector3(399.5,9.5,0), Vector3(-.5,1,0))
	expect(game, Vector3(409.4,9.95,0), Vector3(391.4,9.95,0), "ground", Vector3(400.05,9.95,0), Vector3(.05,1,0))
	# Sub-millimetre grazing contact between subdivisions, and a near miss above it.
	expect(game, Vector3(394,9.99999,0), Vector3(408,9.99999,0), "ground", Vector3(400,9.99999,0), Vector3.UP)
	check(World.trace(game, Vector3(394,10.00001,0), Vector3(408,10.00001,0)).is_empty(), "Barely cleared summit")
	check(World.trace(game, Vector3(391,10.01,0), Vector3(409,10.01,0)).is_empty(), "Cleared summit")
	var strip := Field.world(Field.STRIPS[0][0].lerp(Field.STRIPS[0][1], .1), Field.PAVEMENT)
	expect(game, strip + Vector3.UP*16, strip + Vector3.DOWN*8, "concrete", strip, Vector3.UP)
	var deck := Deck.CENTER + Vector3.UP*Deck.DECK
	expect(game, deck + Vector3.UP*10, deck + Vector3.DOWN*25, "metal", deck, Vector3.UP)
	var island := Deck.CENTER + Vector3(19,40,0)
	expect(game, island + Vector3.LEFT*10, island + Vector3.RIGHT*20, "metal", island, Vector3.LEFT)
	city(game)
	bridges(game)
	game.free()
	print("Gun scenery: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func city(game: Scene) -> void:
	var bottom := PackedVector2Array([Vector2(150,0), Vector2(160,0), Vector2(160,10), Vector2(150,10)])
	var top := PackedVector2Array([Vector2(154,0), Vector2(156,0), Vector2(156,10), Vector2(154,10)])
	var block := Node3D.new()
	game.bay.add_child(block)
	block.set_meta("prisms", [[bottom, 0, 20, top], [bottom, 20, 20.25]])
	game.obstacles.build(game.bay)
	# A complete intermediate cell, sloped side, open space under an overhang and a thin roof.
	expect(game, Vector3(120,10,5), Vector3(265,10,5), "concrete", Vector3(152,10,5), Vector3(-1,.2,0))
	expect(game, Vector3(151,12,5), Vector3(151,25,5), "concrete", Vector3(151,20,5), Vector3.DOWN)
	expect(game, Vector3(151,25,5), Vector3(151,-5,5), "concrete", Vector3(151,20.25,5), Vector3.UP)
	check(World.trace(game, Vector3(140,21,5), Vector3(170,21,5)).is_empty(), "No aircraft padding")


func bridges(game: Scene) -> void:
	var pose: Transform3D = game.bridge.transform
	var a := pose * Vector3(0, 40, -675)
	var b := pose * Vector3(0, 40, -600)
	check(World.trace(game, a, b).is_empty(), "Gap between tower braces")
	# Vertices of the 3 km model land on a 5 cm lattice when it is imported.
	expect(game, a + Vector3.DOWN*15, b + Vector3.DOWN*15, "metal",
			pose * Vector3(0,25,-643.04), pose.basis * Vector3.FORWARD)
	pose = Transform3D(Basis(Vector3.UP,.76), Vector3(2500,50,4000))
	var box := AABB(Vector3(-2,-5,-3), Vector3(4,10,6)).grow(1.5)
	game.coast.obstacles.append([pose * box, [[pose.inverse(), box]]])
	expect(game, pose * (Vector3.LEFT*20), pose * (Vector3.RIGHT*20), "concrete",
			pose * (Vector3.LEFT*2), pose.basis * Vector3.LEFT)
