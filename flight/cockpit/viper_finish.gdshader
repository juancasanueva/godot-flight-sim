shader_type spatial;
#include "res://flight/cockpit/steady.gdshaderinc"
uniform sampler2D finish_map : source_color, filter_linear_mipmap_anisotropic;
uniform vec4 tint : source_color;
uniform float roughness;
uniform float metallic;
uniform vec3 sun_local;
uniform vec3 brow = vec3(0.145, 0.30, 1.16); // Its drop, where it bends down and how steeply.
uniform vec3 ambient = vec3(0.12, 0.17, 0.23); // Skylight that reaches the panel.
uniform float keypad = 1.0; // Strength of the shadow under a projecting keypad.
varying vec3 point;

void vertex() {
	HOLD_STEADY
	point = VERTEX;
}

void fragment() {
	// Occlusion just under the eyebrow and at the foot of the projecting keypad.
	float rim = brow.x + max(0.0, abs(point.x) - brow.y) * brow.z;
	float depth = smoothstep(0.697, 0.755, -point.z);
	float lip = 1.0 - smoothstep(0.0, 0.115, -point.y - rim);
	float pad = keypad * (1.0 - smoothstep(0.128, 0.167, abs(point.x))) *
			(1.0 - smoothstep(0.35, 0.411, -point.y));
	// No canopy bow on either F-16. The hood shades the panel most
	// when the sun is overhead rather than behind the pilot.
	float shade = 1.0 - (0.53 + 0.35 * max(0.0, sun_local.y)) * depth * max(lip, pad);
	float finish = texture(finish_map, UV).r;
	float polished = smoothstep(0.56, 0.94, finish);
	vec3 enamel = mix(tint.rgb * finish, vec3(0.37, 0.39, 0.40), 0.18 * polished);
	ALBEDO = enamel * 0.55 * shade;
	ROUGHNESS = clamp(roughness + 0.17 - 0.27 * polished, 0.25, 0.95);
	METALLIC = metallic;
	SPECULAR = 0.15 + 0.2 * polished;
	EMISSION = enamel * ambient * shade;
}
