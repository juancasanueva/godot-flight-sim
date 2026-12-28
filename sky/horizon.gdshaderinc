uniform vec3 distance_haze : source_color;
// Above the ceiling of the arcade flight model the air is thin and the view opens up:
// 1 below it, see weather.gd.
global uniform float horizon_reach;

// Use horizontal range so climbing doesn't wash out the ground below.
// Land and water converge before the survey ends; Forward+ then adds
// the same directional fog to both, including the low sun at dusk.
float horizon_haze(float range_m) {
	return smoothstep(9500.0 * horizon_reach, 21500.0 * horizon_reach, range_m);
}

void haze_land(float range_m, inout vec3 albedo, inout vec3 emission, out float specular) {
	float fade = horizon_haze(range_m);
	albedo *= 1.0 - fade;
	emission = mix(emission, distance_haze, fade);
	specular = 0.5 * (1.0 - fade);
}
