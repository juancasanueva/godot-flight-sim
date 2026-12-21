shader_type spatial;
render_mode cull_disabled;

#include "res://scenery/relief/road_height.gdshaderinc"
uniform float wetness;
uniform float night;

varying vec4 road_surface;

void vertex() {
	road_surface = vec4(VERTEX, CUSTOM0.x);
	if (span > 0.0) {
		VERTEX.y = road_height(VERTEX.xz, MAIN_CAM_INV_VIEW_MATRIX[3].xyz) + CUSTOM0.x;
		road_surface.y = VERTEX.y;
	}
}

void fragment() {
	DEPTH = FRAGCOORD.z;
	if (span > 0.0) {
		DEPTH = pavement_depth(road_surface, CAMERA_POSITION_WORLD, INV_VIEW_MATRIX, PROJECTION_MATRIX,
				VERTEX, VIEW, FRAGCOORD.z);
	}
	vec3 n = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	NORMAL = dot(n, VIEW) < 0.0 ? -n : n;
	// Signed half-width distinguishes divided one-way carriageways.
	float x = abs(UV.x);
	float w = abs(UV2.x);
	float edge = w - x;
	// UV2.y is clearance beyond the widest intersecting strip, in metres.
	float approach = smoothstep(0.0, 1.2, UV2.y);
	float fade = approach * (1.0 - smoothstep(0.23, 1.4, length(fwidth(UV))));
	float center = 1.0 - smoothstep(0.07, 0.16, abs(x - 0.16));
	// Match the 3.4 m lane spacing used by the traffic texture.
	float divider = UV2.x > 0.0 ? 3.4 : (w >= 7.0 ? 1.7 : 0.0);
	float dash = (1.0 - smoothstep(0.06, 0.16, abs(x - divider))) * step(mod(UV.y, 9.0), 3.2);
	float verge = 1.0 - smoothstep(0.05, 0.15, abs(edge - 0.6));
	vec3 asphalt = vec3(0.10, 0.103, 0.106) + approach * 0.011 * cos(x * 3.65);
	asphalt = mix(asphalt, vec3(0.87, 0.61, 0.09), fade * center * step(5.0, UV2.x));
	float paint = UV2.x <= -5.0 || w >= 7.0 ? max(dash, verge) : verge;
	asphalt = mix(asphalt, vec3(0.76, 0.75, 0.71), paint * fade);
	ALBEDO = asphalt * (1.0 - wetness * 0.36);
	ROUGHNESS = mix(0.83, 0.26, wetness);
	// Alternating pools of warm light from the verges.
	float y = mod(UV.y + 12.0, 76.0);
	float side = y < 38.0 ? -1.0 : 1.0;
	vec2 d = vec2(UV.x - side * (w - 1.0), mod(y, 38.0) - 19.0);
	vec2 spread = d / vec2(8.0, 10.0 + wetness * 7.0);
	float glow = 0.055 + approach * exp(-dot(spread, spread));
	EMISSION = night * vec3(1.0, 0.61, 0.27) * (0.18 + asphalt) * glow;
}
