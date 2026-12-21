extends MeshInstance3D
## Cape Town's "tablecloth". It follows the flight's weather clock, so a
## replay shows the same cloud. Purely visual: it has no contact or lift.

const Geo := preload("res://scenery/cape/geo.gd")
const FLOOR := 600.0
const CEILING := 1330.0
const GRID := Vector2i(96, 72)

var _weather: Node3D
var _cloud := ShaderMaterial.new()


func setup(city: Node3D, weather: Node3D) -> void:
	_weather = weather
	name = "Tablecloth"
	var west := Geo.project(18.3905, -33.9490)
	var east := Geo.project(18.4335, -33.9755)
	var relief := Image.create_empty(GRID.x, GRID.y, false, Image.FORMAT_RF)
	for y in GRID.y:
		for x in GRID.x:
			var p := west + (east - west) * (Vector2(x, y) + Vector2.ONE * 0.5) / Vector2(GRID)
			relief.set_pixel(x, y, Color(city.height_at(p.x, p.y), 0, 0))
	var box := BoxMesh.new()
	box.size = Vector3(east.x - west.x, CEILING - FLOOR, east.y - west.y)
	mesh = box
	position = Vector3((west.x + east.x) / 2, (FLOOR + CEILING) / 2, (west.y + east.y) / 2)
	cast_shadow = SHADOW_CASTING_SETTING_OFF
	_cloud.shader = preload("res://scenery/cape/landmarks/tablecloth.gdshader")
	_cloud.set_shader_parameter("field", weather.atmosphere.get_shader_parameter("field"))
	_cloud.set_shader_parameter("relief", ImageTexture.create_from_image(relief))
	_cloud.set_shader_parameter("low", Vector3(west.x, FLOOR, west.y))
	_cloud.set_shader_parameter("high", Vector3(east.x, CEILING, east.y))
	material_override = _cloud
	_process(0)


## The south-easter picks up after midday and drops in the evening.
## Low storm cloud replaces the sheet instead of adding to it.
static func amount(hour: float, storm: float) -> float:
	var breeze := smoothstep(11.5, 14.5, hour) * (1.0 - smoothstep(20.0, 22.5, hour))
	return breeze * (1.0 - smoothstep(0.1, 0.5, storm))


func _process(_delta: float) -> void:
	var share := amount(_weather.hour, _weather.storm)
	visible = share > 0.02
	if visible:
		_cloud.set_shader_parameter("amount", share)
		_cloud.set_shader_parameter("night", _weather.night_amount)
		_cloud.set_shader_parameter("drift", _weather.drift)
		_cloud.set_shader_parameter("distance_haze", _weather.haze)
		_cloud.set_shader_parameter("sun", _weather.sunlight.global_basis.z)
