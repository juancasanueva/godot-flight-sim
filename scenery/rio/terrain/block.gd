extends "res://scenery/rio/terrain/highways.gd"
## Turn the shared tree candidates into Rio's vegetation: closed forest on
## the hills, palms and shade trees along the shore and between the houses.

const Relief := preload("res://scenery/rio/terrain/relief.gd")
# Five vertices for every corner of a building.
const WALLS := 380000
const FOREST := 24.0
const LEAF := [Color(0.036, 0.075, 0.021), Color(0.053, 0.095, 0.029), Color(0.072, 0.100, 0.028)]

var _relief: Relief


func build_tile(records: Array, heights: Heights) -> void:
	_relief = heights as Relief
	building_budget = WALLS
	super(records, heights)
	if stands:
		stands = _plant(stands)


# Roads lie on the ordinary terrain grid. The peak insets return to that same
# surface around every street, so a sculpted node must not lift a road.
func _node(point: Vector2) -> float:
	if _relief and not _grid.has(point):
		var p := origin + point * (_size / 64.0)
		if _relief.inset(p) >= 0:
			var level: float = _height.call(p.x - origin.x, p.y - origin.y)
			var ground := _relief.coarse(p.x, p.y)
			# Decks keep their own floor above low ground.
			_grid[point] = ground if level <= _relief.sample(p.x, p.y) else maxf(ground, level)
	return super(point)


static func _plant(source: Array) -> Array:
	var grown := [PackedFloat32Array(), PackedFloat32Array(), PackedFloat32Array()]
	for kind in 3:
		var data: PackedFloat32Array = source[kind]
		for i in range(0, data.size(), 16):
			var tree := data.slice(i, i + 16)
			var dice := hash(Vector2(tree[3], tree[11]))
			var share := (dice & 1023) / 1023.0
			var tone := 0.72 + 0.55 * ((dice >> 10) & 255) / 255.0
			var species := 0
			var wide := 1.0
			var tall := 1.0
			if tree[7] > FOREST:
				species = 1 if share > 0.90 else (2 if share < 0.035 else 0)
				wide = 2.05
				tall = 1.15
			else:
				species = 2 if share < lerpf(0.46, 0.12, smoothstep(4.0, FOREST, tree[7])) else 0
				wide = 1.35
				tall = 0.82
			if species == 2:
				wide = 1.25
				tall = 1.15
			elif species == 1:
				wide *= 0.95
				tall *= 1.25
			for j in [0, 2, 8, 10]:
				tree[j] *= wide
			# The shared species differ in height; Rio's have their own shapes.
			tree[5] *= tall / [0.85, 1.22, 1.43][kind] * 1.1
			var color: Color = LEAF[species] * tone
			if species != 2 and dice >> 20 & 63 == 0:
				color = Color(0.15, 0.11, 0.03) # An ipê or cassia in flower.
			tree[12] = color.r
			tree[13] = color.g
			tree[14] = color.b
			grown[species].append_array(tree)
	return grown
