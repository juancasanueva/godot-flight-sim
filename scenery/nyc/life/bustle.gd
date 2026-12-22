extends Node3D
## Everything that moves over the streets of New York: sightseeing helicopters
## and an airship, the Roosevelt Island tram, the elevated railways, and the
## billboards of Times Square. Every pose is a function of the clock alone,
## so replays and photographs find each of them where it was.

const Kit := preload("res://scenery/paris/life/kit.gd")
const Life := preload("res://models/nyc/life.glb")
const Air := preload("res://scenery/nyc/life/air.gd")
const Tram := preload("res://scenery/nyc/life/tram.gd")
const Elevated := preload("res://scenery/nyc/life/elevated.gd")
const Billboards := preload("res://scenery/nyc/life/billboards.gd")

var paint := ShaderMaterial.new()
var air := Air.new()
var tram := Tram.new()
var elevated := Elevated.new()


func setup(bay: Node3D, dress: RefCounted) -> void:
	name = "Bustle"
	paint.shader = preload("res://scenery/harbor/paint.gdshader")
	var kit := Life.instantiate()
	var parts := {}
	for part: MeshInstance3D in kit.get_children():
		var mesh := Kit.repaint(part.mesh)
		mesh.surface_set_material(0, paint)
		parts[str(part.name)] = mesh
	kit.free()
	for moving in [air, tram, elevated]:
		add_child(moving)
		moving.setup(bay, parts)
	var boards := Billboards.build(bay, dress)
	if boards:
		add_child(boards)


func seek(seconds: float) -> void:
	air.seek(seconds)
	tram.seek(seconds)
	elevated.seek(seconds)


func set_night(amount: float) -> void:
	paint.set_shader_parameter("night", amount)


func contact(p: Vector3) -> bool:
	return tram.contact(p)
