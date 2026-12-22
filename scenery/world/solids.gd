extends RefCounted
## Contact shapes exported with a Blender landmark: `solids` are boxes (west,
## east, north, south, bottom, top) and `drums` are elliptical rings (east,
## south, half axes, open share of the radius, bottom, top), in metres.

static func contact(boxes: Array, drums: Array, p: Vector3) -> bool:
	for i in range(0, boxes.size(), 6):
		if p.x > boxes[i] and p.x < boxes[i + 1] and p.z > boxes[i + 2] \
				and p.z < boxes[i + 3] and p.y > boxes[i + 4] and p.y < boxes[i + 5]:
			return true
	for i in range(0, drums.size(), 7):
		if p.y > drums[i + 5] and p.y < drums[i + 6]:
			var reach := Vector2((p.x - drums[i]) / drums[i + 2], (p.z - drums[i + 1]) / drums[i + 3]).length()
			if reach < 1.0 and reach >= drums[i + 4]:
				return true
	return false
