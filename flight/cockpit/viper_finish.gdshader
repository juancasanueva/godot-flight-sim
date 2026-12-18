shader_type spatial;
#include "res://flight/cockpit/shadow.gdshaderinc"
uniform vec4 tint : source_color;

void fragment() {
	// Occlusion just under the eyebrow and at the foot of the projecting keypad.
	float rim = 0.145 + max(0.0, abs(point.x) - 0.30) * 1.16;
	float depth = smoothstep(0.697, 0.755, -point.z);
	float lip = 1.0 - smoothstep(0.0, 0.115, -point.y - rim);
	float pad = (1.0 - smoothstep(0.128, 0.167, abs(point.x))) *
			(1.0 - smoothstep(0.35, 0.411, -point.y));
	float shade = (1.0 - 0.75 * depth * max(lip, pad)) * (1.0 - 0.63 * shadow(point));
	vec2 p = floor(point.xy * 1400.0);
	float grain = fract(52.982 * fract(dot(p, vec2(0.06711, 0.00584))));
	ALBEDO = tint.rgb * mix(0.51, 0.63, grain) * shade;
	ROUGHNESS = 0.72;
	SPECULAR = 0.13;
	EMISSION = tint.rgb * vec3(0.12, 0.17, 0.23) * shade;
}
