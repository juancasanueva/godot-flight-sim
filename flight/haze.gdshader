shader_type spatial;
render_mode unshaded, fog_disabled, depth_draw_never, cull_disabled;
uniform sampler2D screen : hint_screen_texture, filter_linear, repeat_disable;
uniform sampler2D field : filter_linear, repeat_enable;
uniform float thrust;
uniform float afterburner;
uniform float outlet_aspect = 1.0;
uniform float airflow_time;
instance uniform float turbulence_phase = 0.0;

varying vec3 local;

void vertex() {
	// +Y is aft. Move only the downstream ring, keeping the base on the nozzle.
	float downstream = 1.0 - UV.y;
	VERTEX.y -= downstream * (1.0 - afterburner) * 7.0;
	VERTEX.xz *= 1.0 - downstream * (1.0 - afterburner) * 0.32;
	VERTEX.z *= mix(outlet_aspect, 1.0, downstream);
	local = VERTEX;
}

void fragment() {
	float t = 1.0 - UV.y;
	// Independent hot cores race through a slower, broader mixing layer.
	float speed = mix(10.0, 19.0, afterburner);
	vec2 p = vec2(dot(local.xz, vec2(3.5, 4.1)) + turbulence_phase, local.y * 1.2);
	vec2 flow = vec2(0.0, airflow_time * speed);
	vec2 roll = texture(field, (p - flow) / 256.0).rb - 0.5;
	vec2 eddy = texture(field, ((p - flow * 1.35) * 2.4 + roll * 2.2) / 256.0).rb - 0.5;
	vec2 fine = texture(field, ((p - flow * 1.7) * 4.9 + eddy) / 256.0).rb - 0.5;
	vec2 bend = mix(eddy + fine * 0.5, roll + eddy * 0.6, smoothstep(0.05, 0.72, t));
	float pulse = sin(92.0 * t - airflow_time * 22.0 + roll.x * 6.0);
	bend.y += afterburner * 0.21 * pulse * (1.0 - t);

	float mask = smoothstep(0.0, 0.055, t) * (1.0 - smoothstep(0.2, 1.0, t + roll.y * 0.15));
	mask *= smoothstep(0.01, 0.38, abs(dot(NORMAL, VIEW)));
	// Keep the angular deflection isotropic and avoid dragging the edge of the frame.
	vec2 edge = min(SCREEN_UV, 1.0 - SCREEN_UV);
	mask *= smoothstep(0.0, 0.022, min(edge.x, edge.y));
	float strength = mix(0.0045, 0.015, afterburner) * thrust * min(1.0, 22.0 / length(VERTEX));
	vec2 displacement = bend * vec2(VIEWPORT_SIZE.y / VIEWPORT_SIZE.x, 1.0) * strength * mask;
	ALBEDO = texture(screen, SCREEN_UV + displacement).rgb;
	ALPHA = mask;
}
