extends RefCounted
## What the war puts on the ground: vehicles, installations, their wrecks and craters.
## Every family of models shares one material; a missing file leaves plain boxes.
const Kit := preload("res://flight/gunnery/range_models.gd")
const FOLDER := "res://models/campaign/"
const FAMILIES := ["red_air", "red_army", "blue", "site"]
const MOVING := ["Turret", "Dish"]
## Length, height and width in metres for the boxes, and for hulls of what has no file.
const SIZES := {"LongLauncher": Vector3(3, 8, 13), "LongRadar": Vector3(3, 6, 12), "WatchRadar": Vector3(4, 9, 14),
	"MediumLauncher": Vector3(3.3, 3.8, 9.3), "PointDefence": Vector3(2.6, 5, 9), "Flak": Vector3(3.1, 2.6, 6.5),
	"CommandPost": Vector3(2.6, 3.6, 8), "Carrier": Vector3(3.2, 2.6, 7.2), "Transport": Vector3(2.9, 2.5, 7.7),
	"Howitzer": Vector3(3.4, 3, 11), "Rockets": Vector3(2.5, 3.1, 7.4), "SupplyTruck": Vector3(2.5, 3, 7.6),
	"FuelTruck": Vector3(2.5, 3, 8), "Tank": Vector3(3.6, 2.4, 9.5), "Shelter": Vector3(24, 9, 38), "Hangar": Vector3(40, 14, 45),
	"FuelTank": Vector3(24, 11, 24), "Bunker": Vector3(18, 5, 22), "Command": Vector3(24, 6, 18), "Depot": Vector3(18, 7, 40),
	"Tower": Vector3(10, 24, 10), "SiteRadar": Vector3(14, 20, 14), "Power": Vector3(22, 8, 26), "Tents": Vector3(26, 4, 22),
	"Revetment": Vector3(22, 2.6, 20), "Crater": Vector3(14, .8, 14), "CraterSmall": Vector3(7, .5, 7), "Rubble": Vector3(9, 1.6, 7),
	"Abrams": Vector3(3.7, 2.5, 9.8), "Bradley": Vector3(3.3, 3, 6.5), "Paladin": Vector3(3.2, 3.2, 9.1), "Humvee": Vector3(2.2, 1.9, 4.6),
	"CargoTruck": Vector3(2.5, 3.2, 8), "PatriotLauncher": Vector3(3, 6, 13), "PatriotRadar": Vector3(3, 5, 12), "Avenger": Vector3(2.4, 2.9, 5)}

static var _read := 0 # Families read so far.
static var _things := {}


class Thing:
	var mesh: Mesh
	var hull: TriangleMesh: # Made when somebody can hit it.
		get:
			if hull == null:
				hull = mesh.generate_triangle_mesh()
			return hull
	var part: Mesh # A turret or a turning dish, and where it sits.
	var pivot := Transform3D.IDENTITY
	var dish := false


static func find(name: String) -> Thing:
	prepare()
	if not _things.has(name):
		_things[name] = Thing.new()
		_things[name].mesh = Kit.new().vessel() if name == "Warship" else _box(name)
	return _things[name]


## Reads the files ahead of the first look at them; false when they are all here.
static func prepare(count := FAMILIES.size()) -> bool:
	for family: String in FAMILIES.slice(_read, _read + count):
		_read += 1
		var path := FOLDER + family + ".glb"
		if ResourceLoader.exists(path):
			var root := (load(path) as PackedScene).instantiate()
			var paint := _paint(family)
			for node: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
				node.mesh.surface_set_material(0, paint)
				if not node.get_parent() is MeshInstance3D:
					_things[String(node.name)] = _thing(node)
			root.free()
	return _read < FAMILIES.size()


static func _thing(node: MeshInstance3D) -> Thing:
	var thing := Thing.new()
	thing.mesh = node.mesh
	for kind in MOVING:
		var part := node.find_child(node.name + kind, false, false) as MeshInstance3D
		if part:
			thing.part = part.mesh
			thing.pivot = part.transform
			thing.dish = kind == "Dish"
	return thing


static func _paint(name: String) -> Material:
	var paint := ORMMaterial3D.new()
	var sheet := FOLDER + name
	if ResourceLoader.exists(sheet + ".webp"):
		paint.albedo_texture = load(sheet + ".webp")
	if ResourceLoader.exists(sheet + "_normal.webp"):
		paint.normal_enabled = true
		paint.normal_texture = load(sheet + "_normal.webp")
	if ResourceLoader.exists(sheet + "_orm.webp"):
		paint.orm_texture = load(sheet + "_orm.webp")
	return paint


static func _box(name: String) -> Mesh:
	var wreck := name.ends_with("Wreck")
	var size: Vector3 = SIZES.get(name.trim_suffix("Wreck"), Vector3(4, 3, 8))
	var parts := Kit.new()
	var colour := parts.BLACK if wreck else (parts.SAND if size.x < 10 else parts.GREY)
	if wreck:
		size.y *= .5
	parts.box(0, size.y * .5, 0, size.x, size.y, size.z, colour)
	return parts.finish()


## A light shape for shells and seekers in place of an aircraft of many thousand triangles.
static func airframe(bounds: AABB) -> Mesh:
	var parts := Kit.new()
	var s := bounds.size
	var c := bounds.get_center()
	parts.box(c.x, c.y - s.y * .08, c.z, s.x * .17, s.y * .5, s.z * .96, parts.GREY)
	parts.box(c.x, c.y - s.y * .08, c.z + s.z * .12, s.x, s.y * .1, s.z * .34, parts.GREY)
	parts.box(c.x, bounds.position.y + s.y * .72, bounds.end.z - s.z * .16, s.x * .3, s.y * .52, s.z * .2, parts.GREY)
	return parts.finish()
