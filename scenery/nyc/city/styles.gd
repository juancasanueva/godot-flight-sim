extends RefCounted
## What each New York building is made of: chosen from its mapped colour where
## the survey has one, otherwise from its size and neighbourhood.
##
## The choice travels with the footprint, packed in the spare coordinate of
## its first corner: edge + 8 * (kind + 8 * colour). Twenty-one bits are exact
## in single precision.

const Geo := preload("res://scenery/nyc/geo.gd")

enum Kind { BLIND, HOUSE, ROW, BRICK, MASONRY, GLASS, SLAB, LOFT }

const MANHATTAN := [-74.0245, 40.7000, -74.0140, 40.6985, -73.9985, 40.7065, -73.9765, 40.7088,
	-73.9705, 40.7270, -73.9705, 40.7430, -73.9430, 40.7740, -73.9395, 40.7830, -73.9280, 40.7960,
	-73.9335, 40.8100, -73.9330, 40.8340, -73.9080, 40.8730, -73.9240, 40.8800, -73.9560, 40.8500,
	-74.0130, 40.7580, -74.0190, 40.7180]
# Lofts and warehouses: west, south, east, north.
const LOFTS := [
	[-74.0125, 40.7145, -73.9960, 40.7275], [-74.0085, 40.7365, -73.9840, 40.7545],
	[-73.9920, 40.7005, -73.9790, 40.7055], [-73.9700, 40.7080, -73.9520, 40.7250],
	[-73.9600, 40.7400, -73.9280, 40.7600], [-74.0200, 40.6550, -73.9850, 40.6820],
]
# Clusters of recent towers outside Manhattan: centre and reach in metres.
const TOWERS := [[-73.9850, 40.6920, 1100.0], [-73.9440, 40.7470, 1300.0], [-74.0350, 40.7180, 1700.0],
	[-73.9620, 40.7180, 1000.0], [-73.9340, 40.7990, 700.0]]
# The belt of attached houses around the core.
const TERRACES := [-73.955, 40.695, 11500.0]

# Linear colours.
const PALETTE := {
	Kind.HOUSE: [Color(0.52, 0.51, 0.48), Color(0.44, 0.42, 0.37), Color(0.36, 0.38, 0.40), Color(0.46, 0.40, 0.31),
		Color(0.30, 0.16, 0.115), Color(0.36, 0.22, 0.165), Color(0.27, 0.31, 0.29), Color(0.56, 0.55, 0.53)],
	Kind.ROW: [Color(0.165, 0.088, 0.060), Color(0.190, 0.105, 0.072), Color(0.235, 0.105, 0.070), Color(0.27, 0.135, 0.092),
		Color(0.36, 0.30, 0.225), Color(0.43, 0.37, 0.28), Color(0.29, 0.085, 0.058), Color(0.145, 0.082, 0.062)],
	Kind.BRICK: [Color(0.27, 0.105, 0.068), Color(0.235, 0.085, 0.056), Color(0.32, 0.150, 0.098), Color(0.36, 0.215, 0.135),
		Color(0.40, 0.29, 0.185), Color(0.20, 0.095, 0.070), Color(0.43, 0.345, 0.245), Color(0.29, 0.170, 0.120)],
	Kind.MASONRY: [Color(0.49, 0.435, 0.345), Color(0.43, 0.365, 0.270), Color(0.53, 0.485, 0.405), Color(0.37, 0.285, 0.200),
		Color(0.40, 0.375, 0.330), Color(0.46, 0.385, 0.275), Color(0.31, 0.200, 0.135), Color(0.55, 0.525, 0.470)],
	Kind.GLASS: [Color(0.045, 0.085, 0.115), Color(0.060, 0.100, 0.115), Color(0.030, 0.038, 0.046), Color(0.075, 0.115, 0.145),
		Color(0.040, 0.070, 0.068), Color(0.065, 0.050, 0.038), Color(0.095, 0.130, 0.150), Color(0.022, 0.026, 0.032)],
	Kind.SLAB: [Color(0.285, 0.130, 0.088), Color(0.33, 0.185, 0.130), Color(0.55, 0.535, 0.50), Color(0.47, 0.42, 0.34),
		Color(0.25, 0.115, 0.080), Color(0.41, 0.395, 0.365), Color(0.36, 0.24, 0.175), Color(0.52, 0.49, 0.43)],
	Kind.LOFT: [Color(0.50, 0.48, 0.43), Color(0.42, 0.38, 0.30), Color(0.27, 0.115, 0.075), Color(0.33, 0.175, 0.115),
		Color(0.36, 0.355, 0.34), Color(0.46, 0.40, 0.29), Color(0.23, 0.105, 0.075), Color(0.54, 0.525, 0.49)],
}


## A repeatable identity. Both halves of a building cut by a district edge
## share the middle of that cut, so they agree on every random choice.
static func identity(ring: PackedVector2Array, side: float, origin: Vector2) -> int:
	var center := Vector2.ZERO
	for i in ring.size():
		var a := ring[i - 1]
		var b := ring[i]
		center += b
		for axis in 2:
			for edge: float in [0.0, side]:
				if absf(a[axis] - edge) < 0.01 and absf(b[axis] - edge) < 0.01 and a.distance_to(b) > 1.0:
					return hash(Vector2i(((a + b) * 0.5 + origin).round()))
	return hash(Vector2i((center / ring.size() + origin) * 2.0))


static func manhattan(at: Vector2) -> bool:
	var shore := PackedVector2Array()
	for i in range(0, MANHATTAN.size(), 2):
		shore.append(Vector2(MANHATTAN[i], MANHATTAN[i + 1]))
	return Geometry2D.is_point_in_polygon(at, shore)


static func _within(at: Vector2, boxes: Array) -> bool:
	for box in boxes:
		if at.x > box[0] and at.x < box[2] and at.y > box[1] and at.y < box[3]:
			return true
	return false


static func kind_of(world: Vector2, height: float, area: float, dice: int, mapped: Variant) -> Kind:
	var share := (dice & 1023) / 1023.0
	if mapped is Color:
		var paint: Color = mapped
		var bright := paint.get_luminance()
		if paint.r > paint.b * 1.32 and bright < 0.62:
			return Kind.BRICK if height > 13.0 or area > 300.0 else Kind.ROW
		if height > 38.0 and (paint.b >= paint.r * 1.02 or bright < 0.42):
			return Kind.GLASS
		return Kind.MASONRY if height > 14.0 else Kind.LOFT
	var at := Geo.lon_lat(world)
	if manhattan(at):
		var office := at.y < 40.7150 or (at.y > 40.7440 and at.y < 40.7660)
		if height >= 90.0:
			return Kind.GLASS if share < (0.52 if office else 0.34) else (Kind.MASONRY if share < 0.90 else Kind.SLAB)
		if height >= 45.0:
			if share < (0.32 if office else 0.10):
				return Kind.GLASS
			return Kind.SLAB if share > 0.80 else (Kind.MASONRY if share < 0.62 else Kind.BRICK)
		if _within(at, LOFTS) and share < 0.58:
			return Kind.LOFT
		if height >= 22.0:
			return Kind.BRICK if share < 0.62 else (Kind.MASONRY if share < 0.82 else Kind.SLAB)
		if area < 330.0:
			return Kind.ROW if share < (0.62 if at.y > 40.7280 else 0.22) else Kind.BRICK
		return Kind.BRICK if share < 0.66 else Kind.MASONRY
	for cluster in TOWERS:
		if height >= 45.0 and Geo.project(cluster[0], cluster[1]).distance_to(world) < cluster[2]:
			return Kind.GLASS if share < 0.62 else (Kind.MASONRY if share < 0.78 else Kind.SLAB)
	if height >= 28.0:
		return Kind.SLAB if share < 0.62 else Kind.BRICK
	if height >= 12.5 and area > 160.0:
		return Kind.BRICK if share < 0.80 else Kind.SLAB
	if area > 640.0:
		return Kind.LOFT if share < 0.55 else Kind.BRICK
	var reach := Geo.project(TERRACES[0], TERRACES[1]).distance_to(world)
	if share > smoothstep(0.35, 1.0, reach / TERRACES[2]):
		return Kind.ROW if height > 8.5 and share > 0.45 else Kind.BRICK
	return Kind.HOUSE


## The finish as a compact code, ready to share a corner with its edge flag.
static func encode(kind: Kind, dice: int, mapped: Variant) -> int:
	var paint: Color
	if mapped is Color:
		# Mapped colours describe sunlit walls on a white page, often with a
		# plain web colour. Keep the hue, but as brick, stone or tinted glass.
		var flat := mapped as Color
		var limit := 0.52 if kind == Kind.BRICK or kind == Kind.ROW else (0.34 if kind == Kind.GLASS else 0.26)
		var hue := flat.h
		if kind != Kind.GLASS and hue > 0.10 and hue < 0.62:
			# Beige and olive web colours stand for limestone and buff brick.
			hue = 0.088
			limit *= 0.75
		paint = Color.from_hsv(hue, minf(flat.s, limit), clampf(flat.v, 0.22, 0.94)).srgb_to_linear()
		paint = Color(paint.r, paint.g, paint.b) * (0.34 if kind == Kind.GLASS else 0.66)
		var tone := 0.92 + 0.16 * (dice >> 10 & 255) / 255.0
		paint *= tone
	else:
		var tones: Array = PALETTE[kind]
		paint = tones[(dice >> 18) % tones.size()] * (0.84 + 0.32 * (dice >> 10 & 255) / 255.0)
	var code := 0
	for c in [paint.r, paint.g, paint.b]:
		code = code * 32 + clampi(roundi(sqrt(maxf(c, 0.0)) * 31.0), 0, 31)
	return kind + 8 * code


static func kind(code: int) -> Kind:
	return (code & 7) as Kind


static func tint(code: int) -> Color:
	var bits := code >> 3
	var root := Color((bits >> 10 & 31) / 31.0, (bits >> 5 & 31) / 31.0, (bits & 31) / 31.0)
	return Color(root.r * root.r, root.g * root.g, root.b * root.b)
