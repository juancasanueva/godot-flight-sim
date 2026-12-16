shader_type spatial;

uniform sampler2D micro : filter_linear_mipmap, repeat_enable;
varying vec2 canopy_uv;
varying float height;

void vertex() {
	height = VERTEX.y;
	vec2 root = MODEL_MATRIX[3].xz;
	float phase = dot(root, vec2(0.13, 0.21));
	float crown = smoothstep(0.2, 0.8, height);
	// Vary crown spread by tree and bend tips in the prevailing breeze.
	VERTEX.xz *= 1.0 + crown * vec2(sin(phase), cos(phase)) * 0.22;
	VERTEX.x += crown * (0.036 + 0.018 * sin(1.7 * TIME + phase));
	vec3 p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	canopy_uv = (p.xz + p.y * vec2(0.54, 0.81)) / 37.0;
}

void fragment() {
	vec3 leaf = texture(micro, canopy_uv).rgb - 0.5;
	float silhouette = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	if (height > 0.24 && leaf.b < -0.5 + 0.45 * silhouette) {
		discard;
	}
	vec3 bark = vec3(0.064, 0.039, 0.018);
	vec3 tint = mix(bark, COLOR.rgb, smoothstep(0.20, 0.42, height));
	ALBEDO = tint * (0.30 + 0.79 * height) * (1.0 + 1.72 * leaf.b);
	NORMAL = normalize(NORMAL + 0.68 * leaf);
	ROUGHNESS = 1.0;
}
