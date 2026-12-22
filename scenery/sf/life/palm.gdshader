shader_type spatial;
render_mode cull_disabled;
// Date palms: a leaf base trunk, and fronds parted into leaflets.

varying float frond;
varying float shade;

void vertex() {
	frond = COLOR.a;
	shade = COLOR.r;
	vec3 root = MODEL_MATRIX[3].xyz;
	float reach = length(VERTEX.xz);
	float phase = dot(root.xz, vec2(0.13, 0.21)) + dot(VERTEX.xz, vec2(0.7, 0.5));
	VERTEX.y += frond * reach * 0.035 * sin(1.6 * TIME + phase);
	VERTEX.x += frond * reach * 0.02 * sin(1.1 * TIME + phase);
}

void fragment() {
	float fine = 1.0 - smoothstep(0.35, 1.1, fwidth(UV.x));
	float leaflet = abs(fract(UV.x + UV.y * 1.4) - 0.5) * 2.0;
	if (frond > 0.5 && UV.y > 0.12 && leaflet > mix(1.1, 0.66 + 0.2 * (1.0 - UV.y), fine)) {
		discard;
	}
	vec3 bark = vec3(0.16, 0.115, 0.075) * (0.6 + 0.4 * leaflet);
	vec3 leaf = mix(vec3(0.055, 0.092, 0.03), vec3(0.16, 0.21, 0.075), shade);
	ALBEDO = mix(bark, leaf, step(0.5, frond));
	ROUGHNESS = mix(1.0, 0.62, frond);
	SPECULAR = 0.3;
	BACKLIGHT = vec3(0.10, 0.13, 0.04) * frond;
}
