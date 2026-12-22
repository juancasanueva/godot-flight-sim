// Shared by the survey facades and the landmark kits. Include after
// horizon.gdshaderinc, which declares distance_haze.

float cell(vec2 p) {
	vec3 q = fract(p.xyx * vec3(0.1031, 0.1030, 0.0973));
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

// Soft-edged box: half extents, and a feather no finer than a pixel.
float box(vec2 p, vec2 half_size, vec2 feather) {
	vec2 d = smoothstep(-feather, feather, half_size - abs(p));
	return d.x * d.y;
}

// What a pane mirrors: open sky above, and the rooftops across the street.
vec3 mirrored(vec3 ray, vec3 world) {
	float up = ray.y;
	vec3 zenith = distance_haze * vec3(0.30, 0.47, 0.80);
	vec3 sky = mix(distance_haze * vec3(0.92, 0.97, 1.04), zenith, smoothstep(0.0, 0.62, up));
	float bearing = atan(ray.z, ray.x) * 9.0 + dot(world.xz, vec2(0.021, 0.027));
	float roofs = (0.10 + 0.34 * cell(vec2(floor(bearing), 3.0))) * exp(-max(0.0, world.y - 30.0) / 95.0) - 0.02;
	vec3 city = distance_haze * mix(vec3(0.17, 0.17, 0.175), vec3(0.34, 0.31, 0.27), cell(vec2(floor(bearing), 11.0)));
	return mix(sky, city, 1.0 - smoothstep(-0.02, 0.02, up - roofs));
}
