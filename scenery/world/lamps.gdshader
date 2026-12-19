shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never;

#include "res://scenery/world/streetlight.gdshaderinc"

uniform float night;
varying flat float junction;
varying flat vec3 radiance;

void vertex() {
	junction = INSTANCE_CUSTOM.x;
	vec3 center = MODELVIEW_MATRIX[3].xyz;
	// At altitude only the pavement should glow. Never enlarge a point
	// source to keep it visible once the individual bulbs are subpixel.
	float fade = bulb_visibility(length(center));
	radiance = streetlight_tint(MODEL_MATRIX[3].xz) * night * fade;
	float diameter = mix(2.4, 6.0, junction) * step(0.0001, fade);
	POSITION = PROJECTION_MATRIX * vec4(center + vec3(VERTEX.xy * diameter, 0.0), 1.0);
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r2 = dot(p, p);
	float bulb = 1.35 * exp(-r2 * 55.0) + 0.12 * exp(-r2 * 7.0);
	float haze = 0.035 * exp(-r2 * 6.0);
	ALBEDO = radiance * mix(bulb, haze, junction);
	ALPHA = 1.0 - smoothstep(0.75, 1.0, r2);
}
