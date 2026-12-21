shader_type spatial;
render_mode unshaded, cull_front, depth_draw_never, depth_test_disabled, shadows_disabled;
// The south-easter's cloud on Table Mountain: a thin sheet that follows the
// summit, pours over the northern wall and evaporates on the way down.

uniform sampler2D field : repeat_enable, filter_linear;
uniform sampler2D depth : hint_depth_texture, repeat_disable, filter_nearest;
uniform sampler2D relief : repeat_disable, filter_linear;
uniform vec3 low;
uniform vec3 high;
uniform vec3 sun = vec3(0.0, 1.0, 0.0);
uniform vec3 distance_haze : source_color;
uniform float amount = 1.0;
uniform float night = 0.0;
uniform float drift = 0.0;
#include "res://sky/cover.gdshaderinc"

float sheet(vec3 p, bool detail) {
	vec2 uv = (p.xz - low.xz) / (high.xz - low.xz);
	vec2 margin = smoothstep(vec2(0.0), vec2(0.09), min(uv, 1.0 - uv));
	float ground = textureLod(relief, uv, 0.0).r;
	float climb = smoothstep(660.0, 960.0, ground);
	float h = p.y - ground;
	// Air moves north over the summit, then faster and downwards.
	vec3 q = vec3(p.x + 3.0 * drift, p.y * 0.8 + (1.0 - climb) * 14.0 * drift, p.z + 15.0 * drift);
	float roll = noise3(q / vec3(620.0, 260.0, 760.0));
	float billow = 0.6 * noise3(q / vec3(190.0, 90.0, 260.0)) + 0.4 * roll;
	if (detail) {
		billow = 0.72 * billow + 0.28 * noise3(q / vec3(62.0, 38.0, 84.0));
	}
	float top = (35.0 + 150.0 * roll * climb + 70.0 * climb) * amount;
	float body = (1.0 - smoothstep(top * 0.55, top + 25.0, h)) * smoothstep(-45.0, 0.0, h);
	float cover = climb * margin.x * margin.y * amount;
	return body * smoothstep(0.62 - 0.55 * cover, 0.92 - 0.45 * cover, billow + 0.12) * smoothstep(0.02, 0.4, cover);
}

void fragment() {
	vec3 eye = CAMERA_POSITION_WORLD;
	vec3 ray = normalize((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz - eye);
	vec3 a = (low - eye) / ray;
	vec3 b = (high - eye) / ray;
	vec3 entry = min(a, b);
	vec3 exit = max(a, b);
	float start = max(0.0, max(entry.x, max(entry.y, entry.z)));
	float end = min(exit.x, min(exit.y, exit.z));
	float z = textureLod(depth, SCREEN_UV, 0.0).r;
	if (z > 0.0) {
		vec4 hit = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, z, 1.0);
		end = min(end, length(hit.xyz) / max(hit.w, 0.0000001));
	}
	if (end <= start) { discard; }
	const int STEPS = 34;
	float stride = min((end - start) / float(STEPS), 90.0);
	// March the last stretch in front of the rock, where the sheet lies.
	start = max(start, end - stride * float(STEPS));
	float jitter = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))));
	float clear = 1.0;
	float glow = 0.0;
	for (int i = 0; i < STEPS; i++) {
		vec3 p = eye + ray * (start + (float(i) + jitter) * stride);
		float density = sheet(p, true);
		if (density > 0.01) {
			float shade = sheet(p + sun * 55.0, false);
			float loss = exp(-density * stride * 0.017);
			glow += clear * (1.0 - loss) * mix(1.0, 0.36, shade);
			clear *= loss;
			if (clear < 0.02) { break; }
		}
	}
	float alpha = 1.0 - clear;
	if (alpha < 0.004) { discard; }
	glow /= alpha;
	float day = smoothstep(-0.03, 0.34, sun.y);
	vec3 lit = mix(vec3(0.78, 0.40, 0.22), vec3(0.86, 0.87, 0.88), day);
	vec3 shaded = mix(vec3(0.15, 0.15, 0.22), vec3(0.36, 0.42, 0.50), day);
	vec3 color = mix(shaded, lit, smoothstep(0.25, 1.0, glow));
	// The sun direction is reflected below the horizon, so fade its warmth
	// well before the night factor reaches one.
	color = mix(color, vec3(0.012, 0.017, 0.028), smoothstep(0.0, 0.75, night));
	// Match the clear-day ridge haze in ground.gdshader.
	float range_m = length((eye + ray * start).xz - eye.xz);
	range_m = min(range_m, 9500.0 + (clamp(range_m, 15500.0, 32000.0) - 15500.0) * 0.45);
	ALBEDO = mix(color, distance_haze, smoothstep(9500.0, 21500.0, range_m));
	ALPHA = alpha;
}
