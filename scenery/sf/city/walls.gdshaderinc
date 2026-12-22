// Finishes shared by San Francisco's walls and the pieces that stand off
// them. Include after panes.gdshaderinc.

const int BLIND = 0;
const int HOUSE = 1;
const int VICTORIAN = 2;
const int STUCCO = 3;
const int MASONRY = 4;
const int GLASS = 5;
const int CONCRETE = 6;
const int LOFT = 7;

float mottling(vec2 p) {
	vec2 at = floor(p);
	vec2 blend = smoothstep(vec2(0.0), vec2(1.0), fract(p));
	float a = mix(cell(at), cell(at + vec2(1.0, 0.0)), blend.x);
	float b = mix(cell(at + vec2(0.0, 1.0)), cell(at + 1.0), blend.x);
	return mix(a, b, blend.y) - 0.5;
}

float line(float d, float half_width, float feather) {
	return 1.0 - smoothstep(half_width, half_width + feather, abs(d));
}

float storey_of(int kind) {
	const float METRES[8] = { 3.0, 2.9, 3.4, 3.0, 3.3, 3.9, 3.3, 4.2 };
	return METRES[kind];
}

// The colour of the woodwork: white on most houses, a second paint on some.
vec3 trim_of(vec3 paint, float seed) {
	vec3 white = vec3(0.66, 0.64, 0.59);
	return fract(seed * 733.0) < 0.74 ? white : mix(paint * 0.42, vec3(0.50, 0.38, 0.14), step(0.8, fract(seed * 91.0)));
}

// A sash or picture window centred on at. Returns the glazed share. A
// detail of zero leaves the wall blank.
float window(vec2 at, vec2 half_size, vec2 feather, vec3 trim, float room, float near, float detail,
		bool sash, inout vec3 finish, inout vec3 glass) {
	float pane = box(at, half_size, feather);
	float frame = box(at, half_size + vec2(0.13, 0.15), feather) - pane;
	float hood = box(at - vec2(0.0, half_size.y + 0.22), vec2(half_size.x + 0.22, 0.09), feather);
	finish = mix(finish, trim, clamp(frame + hood, 0.0, 1.0) * detail);
	float shadow = box(at - vec2(0.0, half_size.y - 0.09), vec2(half_size.x, 0.10), feather);
	glass *= 1.0 - 0.6 * shadow * near;
	// Curtains and blinds, then the meeting rail over them.
	float drawn = step(0.42, fract(room * 7.0)) * step(at.y, half_size.y * 2.0 * fract(room * 13.0) * 0.4 + half_size.y * 0.2);
	glass = mix(glass, vec3(0.30, 0.29, 0.26), 0.55 * (1.0 - drawn) * step(0.42, fract(room * 7.0)) * near);
	float rail = sash ? line(at.y, 0.035, feather.y) : line(abs(at.x) - half_size.x * 0.52, 0.03, feather.x);
	glass = mix(glass, trim, rail * near);
	return pane;
}

// Lapped boards, and fish-scale shingles between the floors of older houses.
vec3 boards(vec3 paint, vec2 uv, float seed, float pixel) {
	float close = 1.0 - smoothstep(0.03, 0.12, pixel);
	float lap = smoothstep(0.36, 0.5, abs(fract(uv.y / 0.16) - 0.5));
	return paint * (1.0 - 0.22 * lap * close) * (1.0 + 0.10 * mottling(uv / vec2(2.6, 5.0) + seed * 35.0));
}

vec3 lamps(float room, float seed) {
	vec3 light = mix(vec3(1.32, 0.72, 0.31), vec3(1.10, 0.88, 0.60), step(0.62, fract(room * 13.0)));
	return light * (0.55 + 0.9 * fract(room * 41.0));
}

float occupancy(float hour) {
	float late = hour < 6.0 ? 1.0 : smoothstep(20.0, 24.0, hour);
	return 0.46 - 0.26 * late;
}
