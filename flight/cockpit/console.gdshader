shader_type spatial;

uniform vec4 tint : source_color;
uniform float metallic;
uniform float roughness;
uniform bool woven;
#include "res://flight/cockpit/shadow.gdshaderinc"

void fragment() {
	vec2 uv = point.xy + point.z * vec2(0.31, 0.87);
	vec2 weave = sin(vec2(uv.x + uv.y, uv.x - uv.y) * 950.0);
	float brushed = sin(uv.y * 2370.0 + 1.6 * sin(uv.y * 582.0) + uv.x * 32.0);
	float grain = woven ? weave.x * weave.y : brushed;
	grain *= 1.0 - smoothstep(0.0007, 0.002, fwidth(uv.y));
	float shade = 1.0 - 0.71 * shadow(point);
	ALBEDO = tint.rgb * (1.0 + grain * (woven ? 0.35 : 0.10)) * shade;
	METALLIC = metallic;
	ROUGHNESS = clamp(roughness + grain * 0.085 + (1.0 - shade) * 0.32, 0.12, 0.97);
	EMISSION = ALBEDO * vec3(0.07, 0.11, 0.15);
}
