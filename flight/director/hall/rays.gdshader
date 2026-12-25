shader_type canvas_item;
render_mode unshaded, blend_disabled;
// Share of each part of the light that gets past the aircraft to a place on the floor.
uniform sampler2D under : filter_linear, repeat_disable; // 8 less the height of its underside,
uniform sampler2D over : filter_linear, repeat_disable; // and the height of its back, both over the floor.
uniform sampler2D views : filter_linear_mipmap, repeat_enable;
uniform vec3 lamps[40];
uniform int lamp_count = 0;

const float SPAN = 36.0;
const float SIDE = 768.0;
const float ROOF = 5.6; // Nothing of any aircraft is higher over the floor.
const int STEPS = 9;
const int WAYS = 36;

varying vec2 spot;

void vertex() {
	spot = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy / SIDE; // The strip moves over the sheet.
}

float open_way(vec2 from, vec2 per_metre, float reach, float noise) {
	// `per_metre`: how far the ray drifts for each metre it climbs.
	for (int i = 0; i < STEPS; i++) {
		float t = (float(i) + noise) / float(STEPS);
		float high = reach * t * sqrt(t);
		vec2 at = (from + per_metre * high) / SPAN + 0.5;
		// Seen from below the sheet is upside down.
		float low = texture(under, vec2(at.x, 1.0 - at.y)).r;
		if (low > 0.0 && high > 8.0 - low - 0.02 && high < texture(over, at).r + 0.04) {
			return 0.0;
		}
	}
	return 1.0;
}

void fragment() {
	vec2 from = (spot - 0.5) * SPAN;
	vec2 pixel = floor(spot * SIDE);
	float noise = fract(52.9829189 * fract(dot(pixel, vec2(0.06711056, 0.00583715))));
	float all = 0.0;
	float seen = 0.0;
	for (int i = 0; i < lamp_count; i++) {
		vec3 way = lamps[i] - vec3(from.x, -2.0, from.y);
		float d2 = dot(way, way);
		float strength = way.y * way.y / (d2 * d2);
		all += strength;
		if (strength > 0.0006) {
			seen += strength * open_way(from, way.xz / way.y, ROOF, fract(noise + float(i) * 0.618));
		} else {
			seen += strength;
		}
	}
	vec3 whole = vec3(0.0001);
	vec3 passed = vec3(0.0001);
	for (int i = 0; i < WAYS; i++) {
		float u = (float(i) + fract(noise + 0.5)) / float(WAYS);
		float turn = (float(i) * 0.61803399 + noise) * TAU;
		float flat_part = sqrt(u);
		vec3 way = vec3(cos(turn) * flat_part, sqrt(max(1.0 - u, 0.001)), sin(turn) * flat_part);
		vec3 far = max((vec3(-20.0, -2.0, -23.4) - vec3(from.x, -2.0, from.y)) / (way + 0.00001), (vec3(20.0, 11.6, 24.0) - vec3(from.x, -2.0, from.y)) / (way + 0.00001));
		vec3 hit = vec3(from.x, -2.0, from.y) + way * min(far.x, min(far.y, far.z)) - vec3(0.0, 0.4, 0.0);
		vec2 at = vec2(0.5 + atan(hit.x, -hit.z) / TAU, acos(clamp(normalize(hit).y, -1.0, 1.0)) / PI);
		vec3 light = textureLod(views, at, 4.0).gba;
		whole += light;
		vec2 drift = way.xz / way.y;
		passed += light * open_way(from, drift, min(ROOF, 14.0 / max(length(drift), 0.01)), fract(noise + float(i) * 0.7549));
	}
	// Even under the belly some light comes back from the floor and the skin.
	vec4 left = vec4(seen / max(all, 0.0001), passed / whole);
	COLOR = mix(vec4(0.05), vec4(1.0), left);
}
