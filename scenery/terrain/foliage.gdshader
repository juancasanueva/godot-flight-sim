shader_type spatial;

uniform sampler2D micro : filter_linear_mipmap, repeat_enable;
varying vec2 canopy_uv;
varying float height;
varying float canopy;

void vertex() {
	height = VERTEX.y;
	canopy = smoothstep(0.04, 0.12, length(VERTEX.xz));
	vec2 root = MODEL_MATRIX[3].xz;
	float phase = dot(root, vec2(0.13, 0.21));
	float crown = smoothstep(0.2, 0.8, height);
	// Disturb the edges of branches, leaving the central trunk in place.
	float branch = sin(phase + dot(VERTEX, vec3(9.4, 17.0, 7.3)));
	VERTEX.y += branch * canopy * 0.047;
	VERTEX.xz *= 1.0 + branch * canopy * 0.22;
	VERTEX.xz *= 1.0 + crown * vec2(sin(phase), cos(phase)) * 0.22;
	VERTEX.x += crown * (0.036 + 0.018 * sin(1.7 * TIME + phase));
	vec3 p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	canopy_uv = (p.xz + p.y * vec2(0.54, 0.81)) / 37.0;
}

void fragment() {
	vec3 leaf = texture(micro, canopy_uv).rgb - 0.5;
	float silhouette = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	if (canopy > 0.32 && leaf.b < -0.47 + 0.44 * silhouette) {
		discard;
	}
	vec3 bark = vec3(0.064, 0.039, 0.018);
	vec3 tint = mix(bark, COLOR.rgb, max(canopy, smoothstep(0.38, 0.62, height)));
	ALBEDO = tint * (0.30 + 0.79 * height) * (1.0 + 1.72 * leaf.b);
	NORMAL = normalize(NORMAL + 0.68 * leaf);
	ROUGHNESS = 1.0;
}
