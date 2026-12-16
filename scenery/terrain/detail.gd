extends RefCounted

const MARIN := preload("res://scenery/terrain/marin.jpg")
const PRESIDIO := preload("res://scenery/terrain/presidio.jpg")
const DOWNTOWN := preload("res://scenery/terrain/downtown.jpg")
const MICRO := preload("res://scenery/terrain/micro.png")
const GROVES := preload("res://scenery/terrain/groves.png")
const MASK_SIZE := Vector2i(512, 384)


static func apply(bay: Node3D, material: ShaderMaterial) -> void:
	material.set_shader_parameter("marin", MARIN)
	material.set_shader_parameter("presidio", PRESIDIO)
	material.set_shader_parameter("downtown", DOWNTOWN)
	material.set_shader_parameter("micro", MICRO)
	# Each half of the mask samples a zoom-16 inset at 32 cells per tile.
	var mask := GROVES.get_image()
	var tree := _tree()
	var rng := RandomNumberGenerator.new()
	rng.seed = 1873
	var tile: float = bay.SPAN / 80.0
	for region in 2:
		var offset := Vector2(12, 28) if region == 0 else Vector2(16, 42)
		var origin: Vector2 = offset * tile - bay.ORIGIN
		for row in range(0, MASK_SIZE.y, 64):
			for col in range(0, MASK_SIZE.x, 64):
				_patch(bay, tree, mask, rng, origin, tile / 32.0, Vector2i(col, row), region * MASK_SIZE.y)


static func _patch(
		bay: Node3D, tree: Mesh, mask: Image, rng: RandomNumberGenerator,
		origin: Vector2, cell_size: float, start: Vector2i, mask_row: int
) -> void:
	var poses: Array[Transform3D] = []
	var colors := PackedColorArray()
	for y in range(start.y, start.y + 64):
		for x in range(start.x, start.x + 64):
			var shade := mask.get_pixel(x, mask_row + y).r
			if shade == 0.0:
				continue
			var cell := Vector2(x + rng.randf(), y + rng.randf())
			var p := origin + cell * cell_size
			var ground: float = bay.height_at(p.x, p.y)
			if ground < 6.0:
				continue
			var width := rng.randf_range(8.0, 15.0)
			var height := rng.randf_range(9.0, 18.0) * (0.72 + 0.51 * shade)
			var axes := Basis(Vector3.UP, rng.randf() * TAU)
			var size := Vector3(width, height, width)
			var center := Vector3(p.x, ground, p.y)
			poses.append(Transform3D(axes.scaled_local(size), center))
			var leaves := Color(0.095, 0.128, 0.038).lerp(Color(0.033, 0.076, 0.042), shade)
			colors.append(leaves * rng.randf_range(0.76, 1.24))
	bay._scatter(tree, poses, colors, 5100.0)


static func _tree() -> ArrayMesh:
	# Several offset crowns and a buried trunk form one opaque instanced surface.
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var trunk := CylinderMesh.new()
	trunk.radial_segments = 4
	trunk.cap_top = false
	trunk.cap_bottom = false
	trunk.bottom_radius = 0.052
	trunk.top_radius = 0.014
	trunk.height = 0.85
	surface.append_from(trunk, 0, Transform3D(Basis.IDENTITY, Vector3(0, 0.17, 0)))
	var crown := SphereMesh.new()
	crown.radial_segments = 5
	crown.rings = 2
	for lobe in 4:
		var axis := Basis(Vector3.UP, 2.0944 * lobe)
		var size := Vector3(0.61, 0.49, 0.56)
		var center := axis * Vector3(0.26, 0.46 + lobe * 0.073, 0.0)
		if lobe == 3:
			size = Vector3(0.72, 0.56, 0.64)
			center = Vector3(0.045, 0.766, -0.084)
		surface.append_from(crown, 0, Transform3D(axis.scaled_local(size), center))
	var foliage := ShaderMaterial.new()
	foliage.shader = preload("res://scenery/terrain/foliage.gdshader")
	foliage.set_shader_parameter("micro", MICRO)
	surface.set_material(foliage)
	return surface.commit()
