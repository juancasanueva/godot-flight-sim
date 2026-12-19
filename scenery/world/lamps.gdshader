shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never;

uniform float night;
varying flat float junction;
varying flat float distant;

void vertex() {
	junction = INSTANCE_CUSTOM.x;
	vec3 center = MODELVIEW_MATRIX[3].xyz;
	float distance_m = length(center);
	distant = smoothstep(450.0, 3200.0, distance_m);
	// Keep bulbs readable at altitude. The larger junction halos merge
	// into a soft haze over dense street grids, not over unlit terrain.
	float diameter = mix(clamp(distance_m * 0.007, 4.0, 45.0), 19.0 + distant * 135.0, junction);
	POSITION = PROJECTION_MATRIX * vec4(center + vec3(VERTEX.xy * diameter, 0.0), 1.0);
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r2 = dot(p, p);
	float bulb = 3.8 * exp(-r2 * 65.0) + 0.4 * exp(-r2 * 5.0);
	float haze = mix(0.28, 0.06, distant) * exp(-r2 * 4.5);
	ALBEDO = vec3(1.0, 0.56, 0.22) * mix(bulb, haze, junction) * night;
	ALPHA = 1.0 - smoothstep(0.75, 1.0, r2);
}
