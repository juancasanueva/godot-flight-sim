// World space keeps the bulb and its pool in the same neighbourhood across
// tile boundaries. Use the Bay's amber asphalt colour with pockets of LED white.
const vec3 BAY_AMBER = vec3(1.0, 0.61, 0.27);

float bulb_visibility(float distance_m) {
	return 1.0 - smoothstep(200.0, 1400.0, distance_m);
}

vec3 streetlight_tint(vec2 p) {
	float district = sin(p.x * 0.012) * cos(p.y * 0.009) + 0.35 * sin(dot(p, vec2(0.021, 0.015)));
	return mix(BAY_AMBER, vec3(0.78, 0.75, 0.66), smoothstep(0.28, 1.0, district));
}
