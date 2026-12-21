extends "res://scenery/airport/airfield_pavement.gd"
## One georeferenced apron layer below the existing four playable runway meshes.

const Geo := preload("res://scenery/paris/geo.gd")
const CHART := Rect2(-5632, -2816, 9216, 4608)
const PLAN := preload("res://scenery/paris/airports/cdg.json")


# Additional letters for stand references on the runway stroke grid.
const LETTERS := {
	"A": [0,20,32,24,4,14,10], "B": [0,30,33,29,19,18,15,18,14,9,3,0],
	"C": [29,33,31,25,5,1,3,9], "D": [0,30,32,24,14,2,0],
	"E": [34,30,15,18,15,0,4], "F": [34,30,15,18,15,0],
	"G": [29,33,31,25,5,1,3,9,14,12], "H": [30,0,15,19,34,4],
	"J": [32,34,9,3,1,5], "K": [30,0,15,34,15,4],
	"M": [0,30,17,34,4], "N": [0,30,4,34], "P": [0,30,33,29,19,13,10],
	"Q": [8,4,8,2,1,5,25,31,33,29,9,3,2], "S": GLYPHS["5"],
	"U": [30,5,1,3,9,34], "V": [30,2,34], "W": [30,0,17,4,34],
	"X": [30,4,17,34,0], "Y": [30,17,34,17,2], "Z": [30,34,0,4],
}


func _apron(field: Node3D, _site: Dictionary) -> void:
	mapped_taxiways = true
	var origin := Geo.project(2.56762, 49.0041)
	var a := origin + CHART.position + Vector2.RIGHT * CHART.size.x * .5
	var patch: MeshInstance3D = field.surface(self, a, a + Vector2.DOWN * CHART.size.y, true, CHART.size.x, 4.09)
	patch.name = "Airside"
	var material: ShaderMaterial = patch.mesh.material
	material.shader = preload("res://scenery/paris/airports/airside.gdshader")
	material.set_shader_parameter("chart", load("res://scenery/paris/airports/cdg.png"))
	material.set_shader_parameter("grain", preload("res://scenery/terrain/micro.png"))
	material.set_shader_parameter("taxi", true)
	for lamp in PLAN.data.lights:
		_bulb(origin + Vector2(lamp[0], lamp[1]), Color(0.04, 0.65, 0.44))
	for path in PLAN.data.lines:
		var last := _world(origin + Vector2(path[0][0], path[0][1]), 4.105)
		for i in range(1, path.size()):
			var next := _world(origin + Vector2(path[i][0], path[i][1]), 4.105)
			var cap := last.direction_to(next) * .22
			_line(last - cap, next + cap, .53, YELLOW)
			last = next
	var glyphs := GLYPHS.merged(LETTERS)
	for sign in PLAN.data.signs:
		var back := Vector2.DOWN.rotated(-sign[2])
		var across := _world(back.orthogonal(), 0)
		var center := _world(origin + Vector2(sign[0], sign[1]) - back * 5, 4.115)
		var stop := _world(origin + Vector2(sign[0], sign[1]), 4.11)
		_line(stop - across * 4, stop + across * 4, .58, YELLOW)
		for side in [-20, 20]:
			var edge: Vector3 = stop + across * side
			_line(edge, edge + _world(back * 38, 0), .33, WHITE)
		_line(center - across * 7, center + across * 7, 6, Color("292b2e"))
		_text(sign[3], center + Vector3.UP * .02, across * 2.1, _world(-back, 0) * 3.8, .4, glyphs)
