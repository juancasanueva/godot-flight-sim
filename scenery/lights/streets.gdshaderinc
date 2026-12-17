// Both the terrain and the detailed road strips cover parts of the same block.
uniform sampler2D streets : filter_linear_mipmap_anisotropic, repeat_disable;

vec2 street_uv(vec2 p) {
	return (p - vec2(-5000.0, -1800.0)) / 16384.0;
}

vec3 street_light(vec2 p, float intensity) {
	float warmth = noise3(vec3(p * 0.002, 4.0));
	return mix(vec3(2.2, 0.81, 0.21), vec3(1.42, 1.35, 1.11), warmth * warmth) * intensity * night;
}
