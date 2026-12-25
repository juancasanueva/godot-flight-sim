shader_type spatial;
// Mirrored visor of the pilots. UV runs across and up the pane, whose upper
// rim lies in the shade of the helmet.
render_mode cull_back;

uniform vec3 mirror : source_color = vec3(0.50, 0.47, 0.45);

void fragment() {
	float side = abs(UV.x * 2.0 - 1.0);
	float shade = smoothstep(1.02, 0.66, UV.y) * smoothstep(1.0, 0.80, side);
	// The film is a little warmer where one looks through it at a slant.
	float slant = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	ALBEDO = mirror * mix(vec3(1.0), vec3(1.12, 1.0, 0.86), slant) * mix(0.10, 1.0, shade);
	METALLIC = 1.0;
	ROUGHNESS = 0.05;
	AO = mix(0.35, 1.0, shade);
	AO_LIGHT_AFFECT = 0.6;
}
