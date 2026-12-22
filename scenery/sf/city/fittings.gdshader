shader_type spatial;
// Bay windows, cornices, tiled fronts and rooftop pieces (see fittings.gd).
// The instance colour is the paint and its alpha the kind of building; UV2
// holds the half width of a face and its finish. Custom data: identity, then for bays the
// height of their foot, their rise and the storey; otherwise their length.

#include "res://sky/horizon.gdshaderinc"
#include "res://scenery/nyc/city/panes.gdshaderinc"
#include "res://scenery/sf/city/walls.gdshaderinc"

uniform float night = 0.0;
uniform float hour = 12.0;
uniform float wetness = 0.0;

varying flat vec4 piece;
varying flat vec4 paint;
varying flat float finish_id;
varying flat float half_width;
varying vec3 world;

void vertex() {
	piece = INSTANCE_CUSTOM;
	paint = COLOR;
	finish_id = UV2.y;
	half_width = UV2.x;
	vec3 stretch = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
	NORMAL = normalize(NORMAL / (stretch * stretch));
	if (finish_id > 0.9) {
		UV.y *= piece.b;
	} else if (finish_id > 0.6) {
		UV *= piece.gb;
	} else if (finish_id > 0.2) {
		UV.x *= half_width > 0.5 ? stretch.z : piece.g;
	}
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

vec3 tiles(vec2 p, float pixel) {
	float close = 1.0 - smoothstep(0.05, 0.25, pixel);
	float roll = 0.5 + 0.5 * cos(p.x * 25.0);
	float course = smoothstep(0.30, 0.5, abs(fract(p.y / 0.36) - 0.5));
	float tone = cell(floor(p / vec2(0.25, 0.36))) - 0.5;
	return vec3(1.0 + close * (0.35 * tone - 0.45 * (1.0 - roll) - 0.25 * course));
}

void fragment() {
	float seed = piece.r;
	vec2 footprint = fwidth(UV);
	float pixel = max(footprint.x, footprint.y);
	vec2 feather = vec2(0.03) + 0.55 * footprint;
	vec3 finish = paint.rgb;
	float windows = 0.0;
	float room = 0.0;
	float detail = 1.0;
	ROUGHNESS = 0.86;
	if (finish_id > 0.9) {
		int kind = int(round(paint.a * 7.0));
		float above = UV.y + piece.g;
		float pitch = piece.a;
		float level = floor(above / pitch);
		vec2 at = vec2(UV.x, (fract(above / pitch) - 0.5) * pitch);
		detail = 1.0 - smoothstep(0.22, 0.85, pixel / 1.6);
		float near = 1.0 - smoothstep(0.10, 0.55, pixel);
		room = cell(vec2(level, half_width * 9.0) + seed * 93.0 + floor(world.xz * 0.12));
		vec3 trim = trim_of(paint.rgb, seed);
		vec3 glass = vec3(0.024, 0.032, 0.040) * (0.6 + 0.9 * room);
		if (kind != STUCCO) { finish = boards(finish, vec2(UV.x, above), seed, pixel); }
		float tall = kind == STUCCO ? 0.64 : 0.30 * pitch;
		vec2 half_size = vec2(max(0.24, half_width - (kind == STUCCO ? 0.24 : 0.30)), tall);
		if (half_width > 1.2) { half_size.x = half_width - 0.35; }
		windows = window(at - vec2(0.0, 0.05), half_size, feather, trim, room, near, detail, half_width < 1.2, finish, glass);
		windows *= smoothstep(0.55, 0.75, UV.y + 0.35) * step(UV.y, piece.b - 0.35);
		// Panels under the sills and mouldings between the floors.
		float moulding = line(abs(at.y) - 0.5 * pitch, 0.10, footprint.y);
		float lip = max(line(UV.y - piece.b, 0.22, footprint.y), line(UV.y, 0.14, footprint.y));
		float corner = line(abs(UV.x) - half_width, 0.07, footprint.x) * (kind == STUCCO ? 0.0 : 1.0);
		finish = mix(finish, trim, max(max(moulding, lip), corner * 0.8) * (kind == STUCCO ? 0.45 : 0.9));
		finish = mix(finish, glass, windows);
	} else if (finish_id > 0.6) {
		// Shingled gable with an attic light and painted rakes.
		vec3 trim = trim_of(paint.rgb, seed);
		vec2 scale = vec2(cell(floor(UV / vec2(0.20, 0.17) + vec2(0.5 * mod(floor(UV.y / 0.17), 2.0), 0.0))), 0.0);
		finish *= 1.0 + 0.30 * (scale.x - 0.5) * (1.0 - smoothstep(0.03, 0.12, pixel));
		float rake = (1.0 - UV.y / piece.b) * piece.g * 0.5 - abs(UV.x);
		finish = mix(trim, finish, smoothstep(0.24, 0.26 + pixel, rake));
		finish = mix(finish, trim, line(UV.y - 0.12, 0.12, footprint.y));
		vec3 glass = vec3(0.03, 0.04, 0.05);
		vec2 at = UV - vec2(0.0, piece.b * 0.40);
		windows = box(at, vec2(0.42, 0.44), feather);
		finish = mix(finish, trim, box(at, vec2(0.58, 0.60), feather));
		finish = mix(finish, glass, windows);
		room = fract(seed * 57.0);
	} else if (finish_id > 0.4) {
		if (half_width > 0.5) {
			finish = mix(vec3(0.115, 0.108, 0.104), vec3(0.20, 0.17, 0.145), fract(seed * 397.0));
			float course = smoothstep(0.34, 0.5, abs(fract(UV.y * piece.g / 0.5) - 0.5));
			finish *= 1.0 - 0.25 * course * (1.0 - smoothstep(0.05, 0.3, pixel));
		} else {
			finish *= tiles(UV, pixel);
		}
	} else if (finish_id > 0.2) {
		float bracket = mix(0.6, step(0.42, fract(UV.x / 0.62)), 1.0 - smoothstep(0.08, 0.4, footprint.x));
		finish *= 0.62 + 0.42 * bracket;
	} else if (finish_id > 0.1) {
		vec2 grid = abs(fract(UV * vec2(3.0, 1.0)) - 0.5);
		finish = mix(vec3(0.016, 0.022, 0.050), vec3(0.42), smoothstep(0.47, 0.485, max(grid.x, grid.y)));
		ROUGHNESS = 0.16;
		METALLIC = 0.3;
	}
	ALBEDO = finish * (1.0 - 0.18 * wetness);
	if (windows > 0.0) {
		float fresnel = 0.10 + 0.90 * pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 4.0);
		vec3 ray = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, NORMAL), 0.0)).xyz;
		ROUGHNESS = mix(ROUGHNESS, 0.18, windows);
		float occupied = occupancy(hour);
		float lit = mix(occupied * 0.36, smoothstep(0.97 - occupied, 1.03 - occupied, room), detail);
		EMISSION = mirrored(ray, world) * fresnel * windows * (1.0 - night);
		EMISSION += lamps(room, seed) * lit * windows * night * 0.34;
	}
	if (finish_id > 0.9) {
		EMISSION += finish * vec3(1.0, 0.64, 0.32) * night * 0.30 * exp(-max(UV.y + piece.g, 0.0) / 6.5);
	}
	haze_land(length(world.xz - CAMERA_POSITION_WORLD.xz), ALBEDO, EMISSION, SPECULAR);
}
