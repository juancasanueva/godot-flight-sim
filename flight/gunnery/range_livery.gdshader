shader_type spatial;
render_mode cull_disabled;

uniform sampler2D livery : source_color, filter_linear_mipmap_anisotropic;
instance uniform float damage;

void fragment() {
	vec3 paint = texture(livery, UV).rgb;
	float scorch = smoothstep(0.25, 1.0, damage);
	ALBEDO = mix(paint, vec3(0.024, 0.019, 0.016), scorch * 0.86);
	ROUGHNESS = mix(0.3, 0.85, scorch);
	EMISSION = paint * 0.16 * (1.0 - scorch);
}
