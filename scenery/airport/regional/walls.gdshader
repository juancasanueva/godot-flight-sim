shader_type spatial;

uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
uniform bool night = false;
varying vec3 local;

void vertex() {
	local = VERTEX;
}

void fragment() {
	vec3 n = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	NORMAL = dot(n, VIEW) < 0.0 ? -n : n;
	// Physical tiling on the roof and walls without per-building UV charts.
	vec2 m = vec2(local.x + local.y, local.z + local.y);
	float grime = texture(grain, m / 16.0).b - 0.5;
	vec2 joint = abs(fract(m / 4.0) - 0.5);
	vec2 seam = 1.0 - smoothstep(vec2(0), max(fwidth(m) * 0.25, vec2(0.015)), joint);
	float ribs = cos(13.0 * (local.x + local.z));
	ribs *= 1.0 - smoothstep(0.08, 0.28, fwidth(local.x + local.z));
	ALBEDO = COLOR.rgb * (1.0 + grime * 0.24 + ribs * 0.08 - max(seam.x, seam.y) * 0.29);
	if (COLOR.a < 0.75) {
		float x = (local.x + local.z) / 2.5;
		float glass = smoothstep(0.0, max(0.055, fwidth(x)), abs(fract(x) - 0.5));
		ROUGHNESS = 0.18;
		ALBEDO += vec3(0.2) * (1.0 - glass);
		if (night) {
			float lit = 0.25 + 0.7 * fract(sin(floor(x) + floor(local.y / 3.8)) * 482.32);
			EMISSION = COLOR.a < 0.25 ? COLOR.rgb * 6.0 : vec3(1.0, 0.69, 0.36) * glass * lit;
		}
	}
}
