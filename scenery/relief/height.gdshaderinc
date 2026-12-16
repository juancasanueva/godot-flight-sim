// Map metres from the NW corner, shared by terrain and shoreline.
uniform sampler2D relief : filter_linear, repeat_disable;
uniform vec2 gate_uv;
uniform float span;
uniform sampler2D gate : filter_linear, repeat_disable;
uniform vec2 fine_start;
uniform float feather;
uniform vec2 fine_size;

float edge_distance(vec2 map) {
	vec2 local = map - fine_start;
	vec2 edge = min(local, fine_size - local);
	return min(edge.x, edge.y);
}

float elevation(vec2 map) {
	float weight = smoothstep(0.0, feather, edge_distance(map));
	vec2 rg = vec2(0.0);
	if (weight < 1.0) {
		rg = textureLod(relief, map / span, 0.0).rg;
	}
	if (weight > 0.0) {
		vec2 local = (map - fine_start) / fine_size;
		rg = mix(rg, textureLod(gate, local, 0.0).rg, weight);
	}
	return dot(rg, vec2(256.0, 1.0)) * (255.0 / 16.0) - 16.0;
}
