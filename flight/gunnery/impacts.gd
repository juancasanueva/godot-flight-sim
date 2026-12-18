extends Node3D
## One instance per hit, not per particle. Reconstruct the visible window on
## every seek; no clocks, tweens or emitters survive a replay cut.

const SURFACES := ["water", "ground", "concrete", "metal", "explosion"]
const SCAR_LIFE := 6.0
const DURATIONS := [2.8, SCAR_LIFE, SCAR_LIFE, 1.8, 3.8]
var ocean: ShaderMaterial
var _material := ShaderMaterial.new()
var _batch := MultiMesh.new()


func _ready() -> void:
	hide()
	_material.shader = preload("res://flight/gunnery/impact_particles.gdshader")
	if ocean:
		_material.set_shader_parameter("field", ocean.get_shader_parameter("field"))
	_batch.transform_format = MultiMesh.TRANSFORM_3D
	_batch.use_custom_data = true
	_batch.mesh = _burst()
	_batch.instance_count = 768
	_batch.visible_instance_count = 0
	var cloud := MultiMeshInstance3D.new()
	cloud.multimesh = _batch
	cloud.material_override = _material
	cloud.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	cloud.extra_cull_margin = 115
	add_child(cloud)


# The vertex z coordinate carries a stable particle index within a burst.
func _burst() -> ArrayMesh:
	var vertices := PackedVector3Array()
	var indices := PackedInt32Array()
	for i in 53:
		for corner in [Vector2(-1,-1), Vector2(1,-1), Vector2(1,1), Vector2(-1,1)]:
			vertices.append(Vector3(corner.x, corner.y, i))
		for index in [0,1,2, 0,2,3]:
			indices.append(i * 4 + index)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = vertices
	arrays[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


func draw_hits(hits: Array[Dictionary], t: float) -> void:
	var end := hits.size()
	while end > 0 and hits[end - 1].time > t:
		end -= 1
	# Live flight retains the whole replay buffer, including expired hits.
	var first := end
	while first > 0 and end - first < _batch.instance_count and t - hits[first - 1].time < SCAR_LIFE:
		first -= 1
	var count := 0
	for i in range(first, end):
		var hit := hits[i]
		var surface := SURFACES.find(hit.surface)
		var age: float = t - hit.time
		if surface < 0 or age >= DURATIONS[surface]:
			continue
		var n: Vector3 = hit.normal.normalized()
		if n.is_zero_approx():
			n = Vector3.UP
		# X lies in the plane of incidence; Y is the outward surface normal.
		var direction: Vector3 = hit.velocity.normalized()
		var tangent := direction.slide(n)
		if tangent.length_squared() < .00001:
			tangent = n.cross(Vector3.UP if absf(n.y) < .9 else Vector3.RIGHT)
		tangent = tangent.normalized()
		var pose := Transform3D(Basis(tangent, n, tangent.cross(n)), hit.position)
		var seed := fposmod(hit.time * 17.37 + pose.origin.x * .31 + pose.origin.z * .57, 1)
		_batch.set_instance_transform(count, pose)
		_batch.set_instance_custom_data(count, Color(age, surface, absf(direction.dot(n)), seed))
		count += 1
	_batch.visible_instance_count = count
	visible = count > 0
	if visible and ocean:
		for key in ["night", "pacific", "crossing"]:
			_material.set_shader_parameter(key, ocean.get_shader_parameter(key))
