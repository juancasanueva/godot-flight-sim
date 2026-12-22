shader_type spatial;
render_mode cull_disabled;
// Limestone quays, the paved towpath below them and earth banks beyond.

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
	float pixel = max(length(dFdx(world)), length(dFdy(world)));
	float close = 1.0 - smoothstep(0.05, 0.5, pixel);
	vec3 broad = texture(micro, world.xz / 61.0 + world.y / 23.0).rgb - 0.5;
	vec3 fine = texture(micro, vec2(UV.x, UV.y * 1.7) / 7.0).rgb - 0.5;
	vec3 finish;
	ROUGHNESS = 0.9;
	if (COLOR.a < 0.5) {
		// Grass and roots above a strip of wet silt.
		float dry = smoothstep(0.0, 1.6, world.y + 1.5 * broad.b);
		finish = mix(vec3(0.052, 0.047, 0.033), mix(vec3(0.045, 0.071, 0.022), vec3(0.092, 0.099, 0.042), 0.5 + broad.g), dry);
		finish *= 1.0 + 0.9 * fine.b;
	} else {
		vec2 course = UV / vec2(1.15, 0.46);
		if (COLOR.g > 0.5) { course = UV / vec2(0.7, 0.5); }
		if (COLOR.b > 0.5) { course = UV / vec2(1.6, 9.0); }
		course.x += 0.5 * mod(floor(course.y), 2.0);
		vec2 seam = abs(fract(course) - 0.5);
		float joint = smoothstep(0.42, 0.5, max(seam.x - 0.02, seam.y));
		float block = cell(floor(course)) - 0.5;
		finish = mix(vec3(0.235, 0.205, 0.155), vec3(0.345, 0.305, 0.235), 0.5 + 0.9 * broad.b);
		if (COLOR.g > 0.5) { finish = vec3(0.190, 0.176, 0.150) * (1.0 + broad.b); }
		if (COLOR.b > 0.5) { finish *= 1.22; }
		finish *= 1.0 + close * (0.3 * block - 0.42 * joint) + 0.5 * fine.b;
		if (COLOR.r > 0.5) {
			// Rain streaks below the coping; weed and a dark tide line below.
			float streak = smoothstep(0.02, 0.24, texture(micro, vec2(UV.x / 9.0, 0.31)).b - 0.5 + 0.3 * broad.r);
			finish *= 1.0 - 0.42 * streak * smoothstep(0.6, 4.0, world.y);
			float weed = 1.0 - smoothstep(0.15, 1.0, world.y + fine.b);
			finish = mix(finish, vec3(0.036, 0.048, 0.025), 0.85 * weed);
			ROUGHNESS = mix(0.9, 0.4, weed);
		}
	}
	ALBEDO = finish * (1.0 - 0.35 * wetness);
	ROUGHNESS = mix(ROUGHNESS, 0.35, 0.7 * wetness);
	// Light from the lamps along the embankment.
	float lamp = exp(-pow((mod(UV.x, 34.0) - 17.0) / 7.5, 2.0));
	EMISSION = finish * vec3(1.0, 0.62, 0.28) * night * COLOR.a * (0.14 + 0.85 * lamp);
	haze_land(distance(world.xz, CAMERA_POSITION_WORLD.xz), ALBEDO, EMISSION, SPECULAR);
}
