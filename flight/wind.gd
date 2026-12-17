extends RefCounted
## An instantaneous sample at the aircraft, independent of the camera and frame rate.

var velocity: Vector3
var roll_rate := 0.0
var pitch_rate := 0.0

func _init(sky: Node, p: Vector3) -> void:
	var phase: float = sky.drift + p.x*0.0013 + p.z*0.003
	# Slow shifts in direction over faster gusts. Aloft the flow picks up
	# speed and turns toward the upper deck's northwestward drift.
	var shear := smoothstep(220,4100,p.y)
	var heading := 0.36 + 1.04*sin(phase*0.086) - 0.94*shear
	var speed := (8 + 2*sin(phase*1.1)) * (1 + shear)
	velocity = Vector3.LEFT.rotated(Vector3.UP,heading) * speed
	velocity.y = 2*sin(phase*5.2) + sin(phase*13)
	velocity *= sky.rain_at(p)
	# Match the visible edges of both decks, including fair-weather clouds.
	var cloud: float = sky.cloud_at(p)
	if cloud == 0:
		return
	var eddy: float = sky.drift*6.3 + p.dot(Vector3(0.018,0.032,-0.011))
	var lateral := sin(eddy) + 0.45*cos(eddy*2.7)
	var lift := cos(eddy*1.3) + 0.6*sin(eddy*2.1)
	velocity += cloud * Vector3(3*lateral,5*lift,2*sin(eddy*1.8))
	roll_rate = cloud * 0.32 * lateral
	pitch_rate = cloud * 0.08 * lift
