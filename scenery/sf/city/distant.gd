extends RefCounted
## Plain shells for the horizon: two vertices for each corner, with the face
## normals and finishes left to the shader.

const Styles := preload("res://scenery/nyc/city/styles.gd")
const HIDDEN := 3


## Arrays for one cell, or null. Outside the city only large buildings count.
func shell(records: PackedVector3Array, whole: bool) -> Variant:
	var vertices := PackedVector3Array()
	var colors := PackedColorArray()
	var levels := PackedVector2Array()
	var indices := PackedInt32Array()
	vertices.resize(records.size() * 2)
	colors.resize(records.size() * 2)
	levels.resize(records.size() * 2)
	var used := 0
	var i := 0
	while i < records.size():
		var count := int(records[i].x)
		var height := records[i].y
		var base := records[i].z
		var level := records[i + 1]
		var head := i + 2
		i = head + count
		var ring := PackedVector2Array()
		ring.resize(count)
		var first := records[head]
		var area := 0.0
		for k in count:
			var p := records[head + k]
			ring[k] = Vector2(p.x - first.x, p.y - first.y)
		for k in count:
			area += ring[k - 1].cross(ring[k]) * 0.5
		if not whole and (area < 240.0 or area * height < 5200.0):
			continue
		var cap := Geometry2D.triangulate_polygon(ring)
		if cap.is_empty():
			continue
		var top := level.x + height
		var bottom := level.x + base if base > 0.0 else level.y - 1.0
		var tint := Styles.tint(int(level.z))
		tint.a = Styles.kind(int(level.z)) / 7.0
		# Height in half metres, and a random identity in the fraction.
		var style := floorf(height * 2.0) + (0.05 + 0.9 * absf(fposmod(first.x * 0.731 + first.y * 0.377, 1.0)))
		for k in count:
			var p := records[head + k]
			var at := used + 2 * k
			vertices[at] = Vector3(p.x, bottom, p.y)
			vertices[at + 1] = Vector3(p.x, top, p.y)
			colors[at] = tint
			colors[at + 1] = tint
			levels[at] = Vector2(bottom - level.x, style)
			levels[at + 1] = Vector2(height, style)
			if int(p.z) != HIDDEN:
				var a := used + 2 * ((k + count - 1) % count)
				indices.append(a)
				indices.append(at)
				indices.append(at + 1)
				indices.append(a)
				indices.append(at + 1)
				indices.append(a + 1)
		for index in cap:
			indices.append(used + 2 * index + 1)
		used += 2 * count
	if used == 0:
		return null
	vertices.resize(used)
	colors.resize(used)
	levels.resize(used)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = vertices
	arrays[Mesh.ARRAY_COLOR] = colors
	arrays[Mesh.ARRAY_TEX_UV] = levels
	arrays[Mesh.ARRAY_INDEX] = indices
	return arrays
