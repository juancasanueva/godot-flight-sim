shader_type spatial;
render_mode unshaded, fog_disabled, depth_draw_never, cull_disabled;
uniform sampler2D screen : hint_screen_texture, filter_linear, repeat_disable;
uniform sampler2D field : filter_linear, repeat_enable;
uniform float thrust;
uniform float airflow_time;

varying vec3 local;

void vertex() {
	local = VERTEX;
}

void fragment() {
	// Advect a coarse rolling pattern and break up its edges with finer curls.
	float downstream = 1.0 - UV.y;
	vec2 p = vec2(dot(local.xz, vec2(3.5, 4.1)), downstream * 10.0 - airflow_time * 14.0);
	vec2 roll = texture(field, p / 256.0).rb - 0.5;
	vec2 eddy = texture(field, (p * 2.8 + roll * 2.2) / 256.0).rb - 0.5;
	eddy += 0.64 * roll + 0.32 * (texture(field, (p * 5.2 + eddy) / 256.0).rb - 0.5);
	float taper = smoothstep(0.0, 0.09, downstream) * (1.0 - smoothstep(0.22, 1.0, downstream));
	taper *= smoothstep(0.01, 0.42, abs(dot(NORMAL, VIEW)));
	// Hot narrow sheets travel outward through the slower rolling eddies.
	float pulse = sin(58.0 * downstream - airflow_time * 18.0 + roll.x * 6.0);
	eddy.y += 0.18 * pulse * (1.0 - downstream);
	vec2 displacement = eddy * vec2(0.0055, 0.009) * thrust * taper;
	ALBEDO = texture(screen, SCREEN_UV + displacement).rgb;
	ALPHA = taper;
}
