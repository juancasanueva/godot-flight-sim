shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;

void fragment() {
	float age = UV.y;
	float strand = UV.x * 2.0 - 1.0;
	float curl = sin(age * 107.0 + strand * 2.0) + 0.45 * sin(age * 215.0);
	float width = abs(strand + 0.095 * curl * age);
	float core = exp(-8.0 * width * width);
	float thread = exp(-48.0 * (width - 0.42) * (width - 0.42));
	float fringe = 1.0 - smoothstep(0.0, 1.0, abs(strand));
	ALBEDO = COLOR.rgb;
	ALPHA = COLOR.a * (mix(core, fringe, age) + 0.26 * thread) * (0.82 + 0.11 * curl);
}
