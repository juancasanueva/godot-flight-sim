shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;

void fragment() {
	// Emission time, not TIME: texture stays with the ice on pauses and seeks.
	float t = UV.y;
	float x = UV.x * 2.0 - 1.0;
	float eddy = sin(t * 3.2 + x * 2.4) + 0.55 * sin(t * 8.6 - x * 5.0);
	float wisp = sin(t * 15.0 + x * 11.0 + eddy);
	float radius = abs(x + 0.09 * eddy + 0.035 * wisp);
	float core = exp(-4.3 * radius * radius);
	float veil = 1.0 - smoothstep(0.1, 1.0, abs(x));
	ALBEDO = COLOR.rgb * 1.32;
	ALPHA = COLOR.a * veil * (0.32 + 0.68 * core) * (0.85 + 0.09 * eddy + 0.055 * wisp);
}
