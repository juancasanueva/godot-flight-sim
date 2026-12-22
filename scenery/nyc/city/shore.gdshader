shader_type spatial;
render_mode cull_disabled;
// Bulkheads, riprap, marsh banks and the timber piles under the piers. UV is
// metres along the shore and down from the top edge; red names the finish.

#include "res://sky/horizon.gdshaderinc"
uniform sampler2D micro : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float wetness = 0.0;
uniform float night = 0.0;
varying vec3 world;

float cell(vec2 p) {
	vec3 q = fract(p.xyx * vec3(0.1031, 0.1030, 0.0973));
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	int kind = int(round(COLOR.r * 7.0));
	float pixel = max(length(dFdx(world)), length(dFdy(world)));
	float close = 1.0 - smoothstep(0.06, 0.6, pixel);
	vec3 broad = texture(micro, world.xz / 57.0 + world.y / 23.0).rgb - 0.5;
	vec3 fine = texture(micro, vec2(UV.x, UV.y * 1.7) / 6.0).rgb - 0.5;
	vec3 finish;
	ROUGHNESS = 0.9;
	if (kind == 2) {
		// Granite boulders, dark and slick at the waterline.
		vec2 stone = UV / vec2(1.7, 1.25);
		stone.x += 0.5 * mod(floor(stone.y), 2.0);
		float tone = cell(floor(stone));
		vec2 seam = abs(fract(stone) - 0.5);
		float gap = smoothstep(0.30, 0.5, max(seam.x, seam.y) + 0.10 * fine.b);
		finish = mix(vec3(0.145, 0.138, 0.128), vec3(0.330, 0.310, 0.280), tone);
		finish = mix(vec3(0.215, 0.204, 0.186), finish * (1.0 - 0.75 * gap), close);
		NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX) * (vec3(tone - 0.5, 0.0, cell(floor(stone) + 7.0) - 0.5) * 0.9 * close));
	} else if (kind == 3) {
		// Cordgrass over peat.
		float dry = smoothstep(0.1, 1.5, world.y + 1.4 * broad.b);
		vec3 grass = mix(vec3(0.080, 0.092, 0.034), vec3(0.165, 0.150, 0.066), 0.5 + broad.g + 0.6 * fine.r);
		finish = mix(vec3(0.055, 0.046, 0.034), grass, dry) * (1.0 + 0.8 * fine.b);
	} else if (kind == 1) {
		float joint = smoothstep(0.47, 0.5, abs(fract(UV.x / 3.0) - 0.5)) * close;
		finish = vec3(0.345, 0.335, 0.310) * (1.0 + 0.5 * broad.b + 0.4 * fine.b - 0.4 * joint);
	} else if (kind == 4) {
		// A timber apron, and the gloom between the piles that carry it.
		float drop = UV.y;
		float pile = abs(fract(UV.x / 2.4) - 0.5) * 2.4;
		float post = 1.0 - smoothstep(0.17, 0.20 + pixel, pile);
		float plank = cell(vec2(floor(UV.x / 0.30), 3.0)) - 0.5;
		vec3 timber = mix(vec3(0.150, 0.118, 0.086), vec3(0.215, 0.190, 0.155), 0.5 + broad.g + 0.7 * plank * close);
		float apron = 1.0 - smoothstep(1.15, 1.15 + pixel, drop);
		finish = mix(mix(vec3(0.010, 0.013, 0.014), timber * 0.55, mix(0.16, post, close)), timber, apron);
		finish = mix(finish, vec3(0.33, 0.32, 0.30), 1.0 - smoothstep(0.32, 0.34 + pixel, drop));
	} else {
		// Concrete relieving walls, some faced in granite, others sheet piling.
		float stretch = cell(vec2(floor(UV.x / 96.0 + broad.r * 0.1), 5.0));
		vec3 concrete = mix(vec3(0.240, 0.232, 0.212), vec3(0.325, 0.312, 0.285), 0.5 + broad.b);
		vec2 course = UV / vec2(1.5, 0.62);
		course.x += 0.5 * mod(floor(course.y), 2.0);
		vec2 seam = abs(fract(course) - 0.5);
		float joint = smoothstep(0.44, 0.5, max(seam.x, seam.y));
		vec3 granite = vec3(0.255, 0.238, 0.212) * (1.0 + close * (0.5 * (cell(floor(course)) - 0.5) - 0.4 * joint));
		float corrugation = 0.5 + 0.5 * sin(UV.x * 7.2);
		vec3 steel = vec3(0.140, 0.092, 0.066) * mix(1.0, 0.55 + 0.8 * corrugation, close) * (1.0 + broad.g);
		finish = stretch < 0.5 ? concrete : (stretch < 0.8 ? granite : steel);
		float streak = smoothstep(0.02, 0.24, texture(micro, vec2(UV.x / 9.0, 0.31)).b - 0.5 + 0.3 * broad.r);
		finish *= 1.0 - 0.38 * streak;
		finish *= 1.0 + 0.4 * fine.b;
	}
	if (kind != 1) {
		// Weed and a dark tide line.
		float weed = 1.0 - smoothstep(0.25, 1.15, world.y + 0.7 * fine.b);
		finish = mix(finish, vec3(0.026, 0.032, 0.020), 0.82 * weed);
		ROUGHNESS = mix(0.9, 0.4, weed);
	}
	ALBEDO = finish * (1.0 - 0.35 * wetness);
	ROUGHNESS = mix(ROUGHNESS, 0.35, 0.7 * wetness);
	float lamp = exp(-pow((mod(UV.x, 30.0) - 15.0) / 7.0, 2.0));
	EMISSION = finish * vec3(1.0, 0.72, 0.42) * night * (kind == 2 || kind == 3 ? 0.10 : 0.16 + 0.75 * lamp);
	haze_land(distance(world.xz, CAMERA_POSITION_WORLD.xz), ALBEDO, EMISSION, SPECULAR);
}
