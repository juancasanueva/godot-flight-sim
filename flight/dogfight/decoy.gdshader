shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;
// INSTANCE_CUSTOM: age 0-1, layer (0 flare, 1 smoke, 2 chaff), unused, seed.

uniform float night;
uniform float clock;
varying flat vec4 piece;
varying flat float shine;

void vertex() {
	piece = INSTANCE_CUSTOM;
	float distance_m = length(CAMERA_POSITION_WORLD - MODEL_MATRIX[3].xyz);
	float size = 5.5 * (1. - .6 * piece.x);
	if (piece.y > 1.5) {
		size = .75;
	} else if (piece.y > .5) {
		size = mix(2.6, 6.5, piece.x);
	}
	// Keep a distant flare or glint larger than a pixel.
	size = max(size, distance_m * (piece.y > 1.5 ? .0026 : .004));
	shine = pow(max(0., sin(clock * (9. + 14. * piece.w) + piece.w * 80.)), 6.);
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * size, INV_VIEW_MATRIX[1] * size,
		INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
}

void fragment() {
	vec2 q = UV * 2. - 1.;
	float r = length(q);
	if (piece.y < .5) {
		float flicker = .85 + .15 * sin(clock * 71. + piece.w * 40.);
		float star = exp(-26. * abs(q.x * q.y)) * exp(-2.6 * r);
		float core = exp(-34. * r * r) + .22 * exp(-5. * r * r) + .35 * star;
		ALBEDO = mix(vec3(9., 3.2, .9), vec3(16., 13., 9.), exp(-20. * r * r)) * flicker;
		ALPHA = clamp(core * (1. - smoothstep(.72, 1., piece.x)), 0., 1.) * (1. - smoothstep(.8, 1., r));
	} else if (piece.y < 1.5) {
		ALBEDO = mix(vec3(.82, .8, .78), vec3(.06, .055, .06), night) + vec3(2., .8, .2) * exp(-14. * piece.x);
		ALPHA = (1. - smoothstep(.1, 1., r)) * .34 * pow(1. - piece.x, 1.3);
	} else {
		float glint = .5 + 4.5 * shine;
		ALBEDO = vec3(.8, .86, .95) * glint * mix(1., .25, night);
		ALPHA = (1. - smoothstep(.55, 1., max(abs(q.x) * 2.2, abs(q.y)))) * (1. - smoothstep(.55, 1., piece.x)) * (.45 + shine);
	}
}
