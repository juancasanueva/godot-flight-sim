shader_type spatial;
// Buildings beyond the detailed streets, where a window is less than a pixel.
// UV holds height above the ground, and the building's height in half metres
// plus a random identity in the fraction. Alpha is the kind of building.

#include "res://sky/horizon.gdshaderinc"
#include "res://scenery/nyc/city/panes.gdshaderinc"
#include "res://scenery/sf/city/walls.gdshaderinc"

uniform float night = 0.0;
uniform float hour = 12.0;
uniform float wetness = 0.0;
varying vec3 world;
varying flat float style;
varying flat vec4 wall;

void vertex() {
	style = UV.y;
	wall = COLOR;
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec3 n = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	NORMAL = dot(n, VIEW) < 0.0 ? -n : n;
	vec3 face = mat3(INV_VIEW_MATRIX) * NORMAL;
	float height = floor(style) * 0.5;
	float seed = fract(style);
	int kind = int(round(wall.a * 7.0));
	float tone = fract(seed * 397.0);
	float pick = fract(seed * 61.0);
	ROUGHNESS = 0.88;
	if (face.y > 0.6) {
		vec3 roof = mix(vec3(0.42), vec3(0.55, 0.545, 0.53), tone);
		if (pick > 0.30) { roof = mix(vec3(0.28), vec3(0.40), tone); }
		if (pick > 0.56) { roof = mix(vec3(0.255, 0.222, 0.175), vec3(0.35, 0.31, 0.255), tone); }
		if (pick > 0.80) { roof = mix(vec3(0.10), vec3(0.165, 0.158, 0.146), tone); }
		if (kind == HOUSE) { roof = mix(vec3(0.115, 0.098, 0.086), vec3(0.220, 0.190, 0.160), tone); }
		ALBEDO = roof * (1.0 + 0.3 * mottling(world.xz / 5.0));
	} else {
		float glazed = kind == GLASS ? 0.72 : (kind == HOUSE ? 0.13 : 0.27);
		vec2 cells = vec2(dot(world.xz, vec2(face.z, -face.x)) / 2.9, UV.x / 3.2);
		vec2 keep = 1.0 - smoothstep(vec2(0.25), vec2(0.9), fwidth(cells));
		vec2 at = abs(fract(cells) - 0.5);
		float pane = step(at.x, 0.25) * step(at.y, 0.27);
		float windows = kind == GLASS ? glazed : mix(glazed, pane, min(keep.x, keep.y));
		vec3 glass = kind == GLASS ? wall.rgb : vec3(0.030, 0.040, 0.050);
		vec3 finish = kind == GLASS ? wall.rgb * 1.6 + 0.02 : wall.rgb;
		ALBEDO = mix(finish, glass, windows) * (0.66 + 0.34 * smoothstep(0.0, height * 0.8, UV.x));
		float fresnel = 0.12 + 0.88 * pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 4.0);
		EMISSION = distance_haze * fresnel * windows * (kind == GLASS ? 0.55 : 0.30) * (1.0 - night);
		// Lamps gather into small clusters instead of an even glow.
		float occupied = occupancy(hour);
		float room = cell(floor(cells) + seed * 93.0);
		float lit = mix(occupied * 0.36, smoothstep(0.97 - occupied, 1.03 - occupied, room), min(keep.x, keep.y));
		EMISSION += lamps(room, seed) * lit * windows * night * 0.34;
		EMISSION += wall.rgb * vec3(1.0, 0.64, 0.32) * night * 0.42 * exp(-max(UV.x, 0.0) / 6.5);
	}
	ALBEDO *= 1.0 - 0.18 * wetness;
	haze_land(length(world.xz - CAMERA_POSITION_WORLD.xz), ALBEDO, EMISSION, SPECULAR);
}
