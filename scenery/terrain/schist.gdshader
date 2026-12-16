shader_type spatial;
render_mode world_vertex_coords;

uniform sampler2D micro : filter_linear_mipmap, repeat_enable;
varying vec3 point;

void vertex() {
	vec3 rock = textureLod(micro, VERTEX.xz / 47.0, 0.0).rgb - 0.5;
	VERTEX += 3.2 * rock;
	point = VERTEX;
}

void fragment() {
	vec2 face = vec2(point.x - 0.72 * point.z, point.y + 0.16 * point.x + 0.08 * point.z);
	vec3 grain = texture(micro, face / vec2(29.0, 12.0)).rgb - 0.5;
	vec3 seams = texture(micro, face / vec2(80.0, 29.0)).rgb - 0.5;
	float dry = smoothstep(0.25, 2.2, point.y + grain.b);
	ALBEDO = COLOR.rgb * (0.72 + seams.b + 0.86 * grain.b) * mix(0.47, 1.0, dry);
	NORMAL = normalize(NORMAL + (grain + seams) * 0.69);
	ROUGHNESS = mix(0.38, 0.93, dry);
}
