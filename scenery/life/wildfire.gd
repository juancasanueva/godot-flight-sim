extends Node3D
## Fictional burn lines across dense patches of the offline canopy survey.
## Each site owns two draws, regardless of the number of flame fronts or puffs.

const SITES := {
	"Marin": Vector2(-6450, -7000),
	"SanBruno": Vector2(3650, 15825),
	"EastBay": Vector2(25850, 775),
}
const FLAMES := [18, 30, 48]
const SMOKE := [24, 42, 66]

var material := ShaderMaterial.new()
var flames := MultiMeshInstance3D.new()
var smoke := MultiMeshInstance3D.new()
var glow := OmniLight3D.new()
var _lighting := true


func setup(bay: Node3D, sky: Node3D, site: String) -> void:
	name = site
	var center: Vector2 = SITES[site]
	position = Vector3(center.x, bay.height_at(center.x, center.y), center.y)
	material.shader = preload("res://scenery/life/wildfire.gdshader")
	material.set_shader_parameter("field", sky.ocean.get_shader_parameter("field"))
	var rng := RandomNumberGenerator.new()
	rng.seed = int(center.x)
	var line := Vector2.from_angle(rng.randf_range(0, PI))
	# Both layers originate at the same pockets, not on a single horizontal plane.
	var pockets := PackedVector2Array()
	for i in range(-2, 3):
		pockets.append(center + line * (31 * i) + line.orthogonal() * rng.randf_range(-18, 18))
	_build(flames, FLAMES.back(), pockets, rng, bay)
	_build(smoke, SMOKE.back(), pockets, rng, bay)
	flames.custom_aabb = AABB(Vector3(-135, -130, -135), Vector3(270, 320, 270))
	# Include the full wind-bent plume, not just its seed transforms.
	smoke.custom_aabb = AABB(Vector3(-1400, -170, -690), Vector3(1900, 1500, 1380))
	glow.position.y = 25
	glow.omni_range = 143
	glow.light_color = Color("ff682e")
	add_child(glow)


func _build(batch: MultiMeshInstance3D, count: int, pockets: PackedVector2Array,
		rng: RandomNumberGenerator, bay: Node3D) -> void:
	var mesh := MultiMesh.new()
	mesh.transform_format = MultiMesh.TRANSFORM_3D
	mesh.use_custom_data = true
	mesh.mesh = QuadMesh.new()
	mesh.instance_count = count
	for i in count:
		var p := pockets[i % pockets.size()] + Vector2.from_angle(rng.randf() * TAU) * rng.randf_range(1, 21)
		var root := Vector3(p.x, bay.height_at(p.x, p.y), p.y)
		mesh.set_instance_transform(i, Transform3D(Basis.IDENTITY, root - position))
		mesh.set_instance_custom_data(i, Color(rng.randf(), rng.randf(), rng.randf(), float(batch == smoke)))
	batch.multimesh = mesh
	batch.material_override = material
	batch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(batch)


func set_quality(quality: int) -> void:
	flames.multimesh.visible_instance_count = FLAMES[quality]
	smoke.multimesh.visible_instance_count = SMOKE[quality]
	material.set_shader_parameter("density", 42.0 / SMOKE[quality])
	_lighting = quality > 0
	glow.visible = _lighting and glow.light_energy > 0


func update(sky: Node3D, elapsed: float) -> void:
	var rain: float = sky.precipitation_at(position)
	material.set_shader_parameter("elapsed", elapsed)
	material.set_shader_parameter("rain", rain)
	material.set_shader_parameter("night", sky.night_amount)
	# Follow the westbound lower deck. A slow crosswind bends the lofted
	# smoke without whipping the entire column around on each surface gust.
	var heading := 0.26 * sin(sky.drift * 0.038 + position.x * 0.001)
	var wind: Vector3 = Vector3.LEFT.rotated(Vector3.UP, heading) * (4.8 + sky.storm * 3.2)
	material.set_shader_parameter("wind", wind)
	var pulse := sin(elapsed * 5 + position.z) + 0.5 * sin(elapsed * 12)
	glow.light_energy = (3500 + 420 * pulse) * sky.night_amount * (1.0 - 0.94 * rain)
	glow.visible = _lighting and glow.light_energy > 0
