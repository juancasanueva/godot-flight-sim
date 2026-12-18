shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_add;

void fragment() {
	float strand = abs(UV.x * 2.0 - 1.0);
	float core = exp(-24.0 * strand * strand);
	float halo = exp(-4.5 * strand * strand);
	float glow = smoothstep(0.0, 0.9, UV.y) * (1.0-smoothstep(0.89, 1.0, UV.y));
	ALBEDO = vec3(1.0, .28, .04) * halo + vec3(3.2, 2.2, .95) * core;
	ALPHA = glow * COLOR.a;
}
