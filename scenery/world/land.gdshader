shader_type spatial;
render_mode cull_disabled;

uniform sampler2D micro : repeat_enable, filter_linear_mipmap_anisotropic;
varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	// Keep the pattern anchored across tile boundaries. Use a second,
	// rotated scale to avoid a visible grid from cruising altitude.
	vec2 p = world.xz;
	vec2 q = mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8)) * p;
	float cover = texture(micro, p / 2400.0).b * 0.6 + texture(micro, q / 580.0).g * 0.4;
	vec3 grain = texture(micro, p / 83.0).rgb - 0.5;
	vec3 tint = mix(vec3(0.55,0.68,0.54), vec3(1.35,1.22,1.08), cover);
	tint = mix(tint, vec3(1.0), smoothstep(2300.0, 3300.0, world.y));
	ALBEDO = COLOR.rgb * tint * (0.83 + grain.b * 0.32);
	NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX) * vec3(grain.x, 0.0, grain.y) * 0.2);
	ROUGHNESS = 0.94;
}
