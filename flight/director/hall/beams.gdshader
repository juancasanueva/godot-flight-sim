shader_type spatial;
render_mode unshaded, blend_add, cull_front, depth_test_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// Dust in the low sun that comes through the port windows. Followed back along the sun, all beams are
// upright boxes, so the way a look travels through each of them is a matter of a few divisions.
uniform sampler2D depth : hint_depth_texture, repeat_disable, filter_nearest;
uniform vec3 sun; // The way its light travels,
uniform vec3 colour : source_color = vec3(1.0);
uniform float strength = 0.0; // and how much of it a metre of dusty air sends to the eye.

const float WALL = -20.0;
const float FIRST = -21.15; // The first window and its width; one for every bay.
const float WIDE = 4.7;
const float BAY = 5.6;
const float SILL = 5.2;
const float HEAD = 7.9;

varying vec3 place;

void vertex() {
	place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

vec3 back_to_window(vec3 p) { // Metres along the sun, then height and depth in the wall.
	float s = p.x / sun.x;
	return vec3(s, p.y - sun.y * s, p.z - sun.z * s);
}

void fragment() {
	float found = texture(depth, SCREEN_UV).r;
	vec4 there = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, found, 1.0);
	float far = length(there.xyz / there.w);
	vec3 way = normalize(place - CAMERA_POSITION_WORLD);
	vec3 from = back_to_window(CAMERA_POSITION_WORLD - vec3(WALL, 0.0, 0.0));
	vec3 step_on = back_to_window(way);
	step_on = mix(step_on, vec3(0.00001), lessThan(abs(step_on), vec3(0.00001)));
	vec2 a = (vec2(0.0, SILL) - from.xy) / step_on.xy;
	vec2 b = (vec2(60.0, HEAD) - from.xy) / step_on.xy;
	float into = max(max(min(a.x, b.x), min(a.y, b.y)), 0.0);
	float out_of = min(min(max(a.x, b.x), max(a.y, b.y)), far);
	float lit = 0.0;
	for (int i = 0; i < 8; i++) {
		float edge = FIRST + BAY * float(i);
		float c = (edge - from.z) / step_on.z;
		float d = (edge + WIDE - from.z) / step_on.z;
		lit += max(min(out_of, max(c, d)) - max(into, min(c, d)), 0.0);
	}
	// Dust throws light mostly onwards: beams glow when one looks toward the windows.
	float onwards = dot(way, -sun);
	float phase = 0.35 + 1.6 * pow(max(onwards * 0.5 + 0.5, 0.0), 4.0);
	ALBEDO = colour * strength * phase * (1.0 - exp(-lit * 0.09)) * 11.0;
}
