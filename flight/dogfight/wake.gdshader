shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;
// Camera-facing puffs. INSTANCE_CUSTOM: age 0-1, fire 0-1, density 0-1, seed.
// Flames held at the jet use a negative age as their size.

uniform float night;
varying flat vec4 puff;

float noise(vec2 p) {
	vec2 cell = floor(p);
	vec2 f = smoothstep(vec2(0.), vec2(1.), fract(p));
	float n = dot(cell, vec2(1., 57.));
	vec4 s = fract(sin(n + vec4(0., 1., 57., 58.)) * 43758.54);
	return mix(mix(s.x, s.y, f.x), mix(s.z, s.w, f.x), f.y);
}

void vertex() {
	puff = INSTANCE_CUSTOM;
	float size = puff.x < 0. ? 1.3 - puff.x : mix(3.2, 15., pow(puff.x, .7));
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * size, INV_VIEW_MATRIX[1] * size,
		INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
}

void fragment() {
	vec2 q = UV * 2. - 1.;
	float turn = puff.w * 6.28 + puff.x * 1.4;
	vec2 p = mat2(vec2(cos(turn), sin(turn)), vec2(-sin(turn), cos(turn))) * q;
	float cloud = noise(p * 2.3 + puff.w * 61.) * .65 + noise(p * 6.1 - puff.w * 23.) * .35;
	float body = 1. - smoothstep(.25, .98, length(q) + .42 * (cloud - .5));
	float heat = puff.y * (1. - smoothstep(.006, .036, puff.x));
	vec3 smoke = mix(vec3(.035, .034, .036), vec3(.24, .23, .23), cloud * (.35 + puff.x));
	vec3 flame = mix(vec3(2.6, .3, .02), vec3(8., 4.2, .9), smoothstep(.35, .8, cloud + .3 * (1. - length(q))));
	ALBEDO = mix(smoke * mix(1., .1, night), flame, heat);
	ALPHA = body * puff.z * mix(.78 * pow(1. - max(puff.x, 0.), 1.5), .85, heat);
}
