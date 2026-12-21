extends RefCounted
## Both the aircraft-only mask and the complete pavement chart contribute
## to grading. Roads and parking remain open to cars outside the mask.

const BLOCK := 32


# Compress contiguous 32 m cells to strips, keeping the shoreline and gaps
# between runways instead of flattening a single rectangle along the coast.
static func grading(reserved: BitMap, painted: BitMap) -> Array[Rect2]:
	var spans: Array[Rect2] = []
	var size := reserved.get_size()
	var stride := BLOCK / 2
	for y in range(0, size.y, stride):
		var start := -1
		for x in range(0, size.x + 1, stride):
			if x < size.x and _occupied(reserved, painted, x, y, stride):
				if start < 0:
					start = x
			elif start >= 0:
				spans.append(Rect2(start * 2, y * 2, (x - start) * 2, BLOCK))
				start = -1
	return spans


static func _occupied(a: BitMap, b: BitMap, x: int, y: int, stride: int) -> bool:
	for j in range(y, y + stride):
		for i in range(x, x + stride):
			if a.get_bit(i, j) or b.get_bit(i, j):
				return true
	return false
