extends Node3D
## Mount the San Francisco kits (models/sf). Their contact shapes become the
## same prisms the obstacle index and the guns already read from the scenery.

const Reserves := preload("res://scenery/sf/landmarks/reserves.gd")
const Dress := preload("res://scenery/nyc/landmarks/dress.gd")
const KITS := [preload("res://models/sf/downtown.glb"), preload("res://models/sf/monuments.glb"),
	preload("res://models/sf/bay.glb")]
## Floodlit crowns: colour and the height where the light starts.
const CROWNS := {
	"Transamerica": [Color(1.0, 0.96, 0.88), 150.0], "RussBuilding": [Color(1.0, 0.82, 0.55), 92.0],
	"NewMontgomery140": [Color(1.0, 0.84, 0.60), 94.0], "MarkHopkins": [Color(1.0, 0.82, 0.55), 40.0],
	"Fairmont": [Color(1.0, 0.86, 0.66), 4.0], "CityHall": [Color(1.0, 0.84, 0.62), 2.0],
	"OperaHouse": [Color(1.0, 0.84, 0.62), 2.0], "VeteransBuilding": [Color(1.0, 0.84, 0.62), 2.0],
	"TribuneTower": [Color(1.0, 0.72, 0.46), 60.0], "OaklandCityHall": [Color(1.0, 0.84, 0.62), 60.0],
	"SalesforceTower": [Color(0.72, 0.84, 1.0), 288.0], "Claremont": [Color(1.0, 0.86, 0.66), 2.0],
	"ChristTheLight": [Color(1.0, 0.86, 0.62), 3.0], "California345": [Color(1.0, 0.9, 0.7), 138.0],
}
const HUB := Vector3(0, 24.5, 0) # The observation wheel's axle.
const SMALL := 40.0 # Metres. Lower models stop being drawn sooner.

var dress := Dress.new()
var _wheel: Node3D


func setup(bay: Node3D) -> void:
	name = "Landmarks"
	var prisms := []
	var wheel: MeshInstance3D
	for scene: PackedScene in KITS:
		var kit := scene.instantiate()
		for model: MeshInstance3D in kit.get_children():
			model.owner = null
			kit.remove_child(model)
			add_child(model)
			dress.apply(model)
			if model.name == &"SkyStarWheel":
				wheel = model
				continue
			var title := str(model.name)
			var place := Reserves.frame(title)
			var ground: float = 0.0 if title in Reserves.AFLOAT else bay.height_at(place.origin.x, place.origin.y)
			model.position = Vector3(place.origin.x, ground, place.origin.y)
			model.rotation.y = -place.get_rotation()
			prisms.append_array(shapes(place, ground, model.get_meta("extras")))
			if CROWNS.has(title):
				var light: Color = CROWNS[title][0]
				model.set_instance_shader_parameter("crown", Vector4(light.r, light.g, light.b, CROWNS[title][1]))
			model.visibility_range_end = 30000.0 if model.get_aabb().size.y > SMALL else 9000.0
			bay.register_scenery(model)
		kit.free()
	remove_child(wheel)
	get_node("SkyStar").add_child(wheel)
	wheel.position = HUB
	wheel.visibility_range_end = 9000.0
	bay.register_scenery(wheel)
	_wheel = wheel
	set_meta("prisms", prisms)


## Boxes and drums of a kit as [outline, bottom, top] in the Bay's frame.
static func shapes(place: Transform2D, ground: float, data: Dictionary) -> Array:
	var result := []
	var solids: Array = data.solids
	for i in range(0, solids.size(), 6):
		var outline := place * PackedVector2Array([Vector2(solids[i], solids[i + 2]), Vector2(solids[i + 1], solids[i + 2]),
			Vector2(solids[i + 1], solids[i + 3]), Vector2(solids[i], solids[i + 3])])
		result.append([outline, ground + solids[i + 4], ground + solids[i + 5]])
	var drums: Array = data.drums
	for i in range(0, drums.size(), 7):
		var centre := Vector2(drums[i], drums[i + 1])
		var reach := Vector2(drums[i + 2], drums[i + 3])
		var sides := 16 if reach.x < 40.0 else 32
		var rim := PackedVector2Array()
		for k in sides:
			rim.append(centre + Vector2.from_angle(TAU * k / sides) * reach)
		if drums[i + 4] <= 0.0:
			result.append([place * rim, ground + drums[i + 5], ground + drums[i + 6]])
			continue
		# An open bowl: one wedge of the ring per side.
		for k in sides:
			var a := rim[k]
			var b := rim[(k + 1) % sides]
			var wedge := PackedVector2Array([a, b, centre.lerp(b, drums[i + 4]), centre.lerp(a, drums[i + 4])])
			result.append([place * wedge, ground + drums[i + 5], ground + drums[i + 6]])
	return result


func follow(facades: ShaderMaterial, clock: float) -> void:
	dress.follow(facades, clock)
	_wheel.rotation.z = fposmod(clock * 0.05, TAU)
