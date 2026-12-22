shader_type spatial;
// The walls of the landmark kits, drawn window by window. The spacing comes
// from the Blender material's name (see dress.gd) and the position from the
// model itself, so a plain box or a leaning crystal needs no texture.

#include "res://sky/horizon.gdshaderinc"
#include "res://scenery/nyc/city/panes.gdshaderinc"

uniform vec3 frame : source_color = vec3(0.6);
uniform vec3 pane : source_color = vec3(0.1);
uniform vec3 spandrel : source_color = vec3(0.4);
uniform vec2 pitch = vec2(1.5, 4.0); // bay and storey, metres
uniform vec2 glazed = vec2(0.9, 0.8); // share of each
uniform float mirror = 0.4;
uniform float office = 1.0;
uniform float night = 0.0;
uniform float hour = 12.0;
// Colour of the floodlit crown, and the height where it begins.
instance uniform vec4 crown = vec4(0.0, 0.0, 0.0, 10000.0);

varying vec3 place;
varying vec3 world;
varying flat vec3 facing;

void vertex() {
	place = VERTEX;
	facing = NORMAL;
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec3 outward = normalize(facing);
	float seed = fract(dot(NODE_POSITION_WORLD.xz, vec2(0.0137, 0.0291)));
	if (abs(outward.y) > 0.86) {
		// Flat roofs: gravel, seams and walkways.
		float pixel = max(fwidth(place.x), fwidth(place.z));
		float close = 1.0 - smoothstep(0.1, 0.8, pixel);
		vec2 sheet = place.xz / vec2(2.4, 9.0);
		float seam = smoothstep(0.46, 0.5, abs(fract(sheet.x) - 0.5));
		ALBEDO = vec3(0.21, 0.207, 0.20) * (1.0 + close * (0.18 * (cell(floor(sheet)) - 0.5) - 0.2 * seam));
		ROUGHNESS = 0.9;
	} else {
		vec3 along = normalize(cross(vec3(0.0, 1.0, 0.0), outward));
		vec2 uv = vec2(dot(place, along), place.y / max(0.3, sqrt(1.0 - outward.y * outward.y)));
		vec2 footprint = max(fwidth(uv), vec2(0.0001));
		float pixel = max(footprint.x, footprint.y);
		vec2 cells = uv / pitch;
		vec2 at = (fract(cells) - 0.5) * pitch;
		vec2 half_size = 0.5 * pitch * glazed;
		vec2 keep = 1.0 - smoothstep(vec2(0.22), vec2(0.85), footprint / pitch);
		vec2 feather = vec2(0.02) + 0.55 * footprint;
		vec2 open = smoothstep(-feather, feather, half_size - abs(at));
		// Continuous bands and full-height fins have no edge on one side.
		open = mix(open, vec2(1.0), step(vec2(0.995), glazed));
		open = mix(glazed, open, keep);
		float window = open.x * open.y;
		float room = cell(floor(cells) + seed * 93.0 + dot(floor(outward.xz * 3.0 + 0.5), vec2(17.0, 29.0)));
		float level = floor(cells.y);
		vec3 finish = mix(frame, spandrel, open.x);
		finish *= 1.0 + 0.10 * (cell(vec2(level, seed * 57.0)) - 0.5) * keep.y;
		// Joints in the cladding, seen only from close by.
		float near = 1.0 - smoothstep(0.03, 0.18, pixel);
		finish *= 1.0 - 0.16 * near * smoothstep(0.46, 0.5, abs(fract(uv.y / 0.9) - 0.5));
		vec3 glass = pane * (0.55 + 0.75 * room);
		// A blind drawn part of the way down some windows.
		float blind = step(0.62, fract(room * 7.0)) * step(half_size.y * (1.4 * fract(room * 23.0) - 0.4), at.y) * keep.y;
		glass = mix(glass, vec3(0.32, 0.30, 0.27), 0.45 * blind * (1.0 - night) * (1.0 - office * 0.5));

		float facing_ratio = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
		float fresnel = mirror + (1.0 - mirror) * pow(1.0 - facing_ratio, 4.0);
		vec3 ray = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, NORMAL), 0.0)).xyz;
		ray += (vec3(cell(vec2(room, 1.7)), cell(vec2(room, 5.1)), cell(vec2(room, 9.3))) - 0.5) * 0.035 * min(keep.x, keep.y);
		vec3 reflection = mirrored(normalize(ray), world) * mix(vec3(1.0), pane * 5.0 + 0.45, 0.45);

		float shade = 0.62 + 0.38 * smoothstep(0.0, 34.0, place.y);
		ALBEDO = mix(finish, glass, window) * shade;
		ROUGHNESS = mix(0.72, 0.08, window);
		METALLIC = mix(0.05, 0.3, window * mirror * 2.0);

		float late = hour < 6.0 ? 1.0 : smoothstep(20.0, 24.0, hour);
		float occupied = mix(0.40 - 0.22 * late, 0.54 - 0.32 * late, office);
		occupied *= mix(1.0, 0.25 + 1.5 * cell(vec2(seed * 43.0, level)), office);
		float lit = smoothstep(0.97 - occupied, 1.03 - occupied, room);
		vec3 lamp = mix(vec3(1.32, 0.74, 0.32), mix(vec3(1.0, 0.92, 0.76), vec3(0.82, 0.94, 1.0), step(0.7, seed)), office);
		lamp *= 0.55 + 0.9 * fract(room * 41.0);
		EMISSION = lamp * mix(occupied * 0.55, lit, min(keep.x, keep.y)) * window * night * 0.5;
		EMISSION += finish * vec3(1.0, 0.64, 0.32) * night * 0.42 * exp(-max(place.y, 0.0) / 7.0);
		// Floodlights at each setback throw light up the stone.
		float reach = smoothstep(crown.a - 1.0, crown.a + 5.0, place.y);
		EMISSION += (finish + 0.05) * crown.rgb * night * reach * (0.6 + 0.8 * exp(-mod(place.y - crown.a, 36.0) / 14.0)) * (1.0 - 0.7 * window);
		EMISSION += reflection * fresnel * window * (1.0 - night) * shade;
	}
	haze_land(length(world.xz - CAMERA_POSITION_WORLD.xz), ALBEDO, EMISSION, SPECULAR);
}
