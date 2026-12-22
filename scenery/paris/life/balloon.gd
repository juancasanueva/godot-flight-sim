extends Node3D
## The tethered balloon of parc André-Citroën rises to 150 m and returns.
## Presentation only, without contact.

const Geo := preload("res://scenery/paris/geo.gd")
const Life := preload("res://models/paris/life.glb")
const SITE := Vector2(2.27440, 48.84130)
const TOP := 150.0
const CYCLE := 420.0

var craft := MeshInstance3D.new()
var _tether := MeshInstance3D.new()


func setup(city: Node3D) -> void:
	name = "TetheredBalloon"
	position = Geo.world(SITE.x, SITE.y, 0)
	position.y = city.height_at(position.x, position.z)
	var kit := Life.instantiate()
	craft.mesh = (kit.get_node("Balloon") as MeshInstance3D).mesh
	kit.free()
	craft.visibility_range_end = 14000
	add_child(craft)
	var rope := CylinderMesh.new()
	rope.top_radius = 0.06
	rope.bottom_radius = 0.06
	rope.height = 1.0
	rope.radial_segments = 5
	_tether.mesh = rope
	_tether.visibility_range_end = 1500
	_tether.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_tether)
	seek(0.0)


func seek(seconds: float) -> void:
	# Load at the bottom, climb, stay for the view, come down.
	var t := fposmod(seconds / CYCLE + 0.42, 1.0)
	var lift := smoothstep(0.10, 0.36, t) * (1.0 - smoothstep(0.66, 0.92, t))
	var sway := Vector3(sin(seconds * 0.11), 0, cos(seconds * 0.083)) * 7.0 * lift
	craft.position = sway + Vector3.UP * (1.0 + TOP * lift)
	craft.rotation.y = seconds * 0.03
	var rope := craft.position
	_tether.position = rope * 0.5
	_tether.basis = Basis(Quaternion(Vector3.UP, rope.normalized())).scaled_local(Vector3(1, rope.length(), 1))
