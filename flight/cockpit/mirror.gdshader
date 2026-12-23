shader_type spatial;
render_mode unshaded, fog_disabled, cull_disabled;
#include "res://flight/cockpit/steady.gdshaderinc"

uniform sampler2D aft : source_color, filter_linear, repeat_disable;
uniform float side;
uniform vec2 shape = vec2(2.0, 1.0); // Width and height of the glass.
uniform float turn = 0.0; // How far the glass lies over, clockwise from behind it.
uniform vec2 span = vec2(-0.26, 0.95); // Part of the picture that it shows.
uniform float cut = 1.0; // 0 for glass whose outline and rim are in the model.

void vertex() {
	HOLD_STEADY
}

void fragment() {
	vec2 p = (UV - 0.5) * shape;
	// The aft camera's right is the aircraft's left. Overlap the two
	// fields slightly so a target dead astern stays in both mirrors.
	vec2 ray = p * (0.97 + 0.06 * dot(p, p));
	ray = vec2(cos(turn) * ray.x + sin(turn) * ray.y, cos(turn) * ray.y - sin(turn) * ray.x);
	vec2 sample_uv = vec2(0.5 - side * 0.225, 0.5) + ray * span;
	vec3 silver = texture(aft, sample_uv).rgb * vec3(0.83, 0.92, 0.98);
	silver += vec3(0.016, 0.025, 0.033) * smoothstep(0.04, 0.34, -p.y + side * p.x * 0.13);
	vec2 edge = abs(p) - (shape * 0.5 - 0.2);
	float d = length(max(edge, vec2(0.0))) - 0.12;
	float aa = max(fwidth(d), 0.001);
	if (d * cut > 0.08) {
		discard;
	}
	float lip = 1.0 - smoothstep(0.0, 0.012 + aa, abs(d - 0.033));
	vec3 rim = vec3(0.008, 0.012, 0.017) + vec3(0.16, 0.21, 0.24) * lip * (0.6 - p.y);
	ALBEDO = mix(silver, rim, smoothstep(-aa, aa, d) * cut);
}
