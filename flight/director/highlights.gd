extends RefCounted
## Index the original ring, not copies of it. Prefer one distinct moment
## in each chapter so a long turn cannot crowd out the entire reel.
var clips: Array[Vector2] = []
var length := 0.0

func edit(reel: RefCounted) -> void:
	var seconds: float = reel.duration()
	var chapters := clampi(floori(seconds/5),1,3)
	for chapter in chapters:
		var low := chapter * seconds / chapters
		var high := (chapter + 1) * seconds / chapters
		var span := minf(3.6,high-low)
		var best := -1.0
		var peak := low
		for k in range(ceili(low*reel.tick_rate),floori(high*reel.tick_rate)+1):
			var i: int = (reel.cursor+k)%reel.history.size()
			var pose: Vector4 = reel.history[i]
			var attitude: Vector4 = reel.attitudes[i]
			var score := absf(attitude.z) + 0.55*absf(attitude.x) + pose.w/500.0
			score += 0.7*(1.0-smoothstep(0,240,pose.y))
			if score > best:
				best = score
				peak = float(k)/reel.tick_rate
		clips.append(Vector2(clampf(peak-span*.45,low,high-span),span))
		length += span

func original_time(at: float) -> float:
	for clip in clips:
		if at < clip.y:
			return clip.x+at
		at -= clip.y
	return clips.back().x + clips.back().y

# A continuous orbit in the level frame. Interpolating azimuth rather
# than coordinates keeps the camera outside the jet during a side swap.
func track(camera: Camera3D, plane: RefCounted, bay: Node3D, at: float) -> void:
	var t := smoothstep(0,length,at)
	var azimuth: float = plane.yaw - 2.12 + 4.64*t
	var elevation := 0.23 + 0.58*pow(sin(PI*t),2)
	var arm := Basis(Vector3.UP,azimuth) * Basis(Vector3.RIGHT,-elevation)
	var focus: Vector3 = plane.position
	camera.position = focus + arm.z * (21.5 + 6.0*cos(TAU*t))
	camera.position.y = maxf(camera.position.y,bay.height_at(camera.position.x,camera.position.z)+2.5)
	camera.fov = 34.0 + 5.0*sin(PI*t)
	camera.look_at(focus,Vector3.UP)
