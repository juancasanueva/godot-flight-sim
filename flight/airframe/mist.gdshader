shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;

uniform float strength;
uniform vec3 tint : source_color;
uniform float airflow_time;
uniform float flex;

void vertex() {
	VERTEX.y += flex * max(abs(VERTEX.x) - 1.54, 0.0);
	float undulation = sin(VERTEX.x * 6.0 + VERTEX.z * 3.1 - airflow_time * 7.0);
	VERTEX.y += COLOR.r * 0.055 * undulation * UV.y;
}

void fragment() {
	float layer = COLOR.r;
	float flow = UV.y * 13.0 - airflow_time * 8.0;
	float span = UV.x + 0.021 * sin(flow + layer * 2.0);
	float strands = sin(64.0 * span + sin(31.0 * span + flow) + layer);
	float body = 0.73 + 0.16 * strands + 0.11 * sin(22.0 * span - flow);
	float edge = smoothstep(0.0, 0.18, UV.x) * (1.0 - smoothstep(0.74, 1.0, UV.x));
	float curl = smoothstep(0.0, 0.36, UV.y) * (1.0 - smoothstep(0.47, 1.0, UV.y));
	ALBEDO = tint;
	ALPHA = strength * edge * curl * body * mix(0.107, 0.009, layer);
}
