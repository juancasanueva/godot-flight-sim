shader_type spatial;
render_mode cull_disabled;
// Paris streets, limestone fronts, mansards and party walls. Vertex colour
// is the wall's finish; its alpha names the kind of building (see block.gd).
// Opaque white marks the permanent skyline of towers.

#include "res://scenery/world/streetlight.gdshaderinc"
#include "res://sky/horizon.gdshaderinc"

uniform float night = 0.0;
uniform float hour = 12.0;
uniform float wetness = 0.0;
uniform sampler2D region : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D core_photo : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D micro : filter_linear_mipmap, repeat_enable;
uniform vec2 origin;
uniform vec2 span;
uniform vec2 core_origin;
uniform vec2 core_size;
uniform vec2 tile_span;

varying flat vec2 building;
varying flat float horizontal;
varying flat float side;
varying flat float radius;
varying flat vec4 wall;
varying vec3 world;

void vertex() {
	if (UV2.x != 0.0) {
		// Extend only the buried foot of a long tower wall over dips.
		if (UV2.y >= 40.0 && NORMAL.y < 0.5 && UV.y < 0.0) {
			VERTEX.y -= 6.0;
			UV.y -= 6.0;
		}
		// Neighbours can share a face. A stable depth priority keeps one in front.
		vec3 eye = transpose(mat3(MODELVIEW_MATRIX)) * (-MODELVIEW_MATRIX[3].xyz);
		VERTEX += (eye - VERTEX) * (0.00005 * abs(UV2.x));
	}
	building = UV2;
	horizontal = NORMAL.y;
	side = dot(NORMAL.xz, vec2(17.0, 29.0));
	radius = UV2.x == 0.0 && UV2.y > 0.0 ? UV2.y : abs(UV.x);
	wall = COLOR;
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float cell(vec2 p) {
	vec3 q = fract(p.xyx * vec3(0.1031, 0.1030, 0.0973));
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float mottling(vec2 p) {
	vec2 at = floor(p);
	vec2 blend = smoothstep(vec2(0.0), vec2(1.0), fract(p));
	float a = mix(cell(at), cell(at + vec2(1.0, 0.0)), blend.x);
	float b = mix(cell(at + vec2(0.0, 1.0)), cell(at + 1.0), blend.x);
	return mix(a, b, blend.y) - 0.5;
}

// Soft-edged box: half extents, and a feather no finer than a pixel.
float box(vec2 p, vec2 half_size, vec2 feather) {
	vec2 d = smoothstep(-feather, feather, half_size - abs(p));
	return d.x * d.y;
}

vec3 photo(vec2 p, float lod) {
	vec2 uv = (p - origin) / span;
	vec3 aerial = textureLod(region, uv, max(0.0, lod - 1.0)).rgb;
	vec2 inset = (uv * tile_span - core_origin) / core_size;
	vec2 edge = min(inset, 1.0 - inset) * core_size;
	return mix(aerial, textureLod(core_photo, inset, lod + 1.0).rgb, smoothstep(0.0, 0.2, min(edge.x, edge.y)));
}

// Zinc sheets with standing seams, some patched, some painted slate.
vec3 zinc(vec2 p, float seed, float pixel) {
	float slate = step(0.80, fract(seed * 61.0));
	vec3 base = mix(vec3(0.118, 0.130, 0.146), vec3(0.205, 0.217, 0.230), fract(seed * 397.0));
	base = mix(base, vec3(0.100, 0.107, 0.120), slate);
	vec2 sheet = vec2(p.x / 0.62, p.y / 3.4 + floor(p.x / 0.62) * 0.37);
	float close = 1.0 - smoothstep(0.06, 0.40, pixel);
	float seam = smoothstep(0.38, 0.5, abs(fract(sheet.x) - 0.5));
	float patchy = cell(floor(sheet) + seed * 91.0) - 0.5;
	float weather = mottling(p / 4.1 + seed * 53.0);
	return base * (1.0 + close * (0.24 * seam + 0.30 * patchy) + 0.34 * weather);
}

vec3 tiles(vec2 p, float seed, float pixel) {
	float kind = fract(seed * 61.0);
	float tone = fract(seed * 397.0);
	vec3 base = mix(vec3(0.255, 0.098, 0.052), vec3(0.330, 0.152, 0.088), tone);
	if (kind > 0.58) { base = mix(vec3(0.150, 0.085, 0.062), vec3(0.215, 0.130, 0.095), tone); }
	if (kind > 0.82) { base = mix(vec3(0.075, 0.082, 0.095), vec3(0.150, 0.155, 0.165), tone); }
	vec2 course = p / vec2(0.26, 0.34);
	float close = 1.0 - smoothstep(0.06, 0.36, pixel);
	float lip = smoothstep(0.36, 0.5, abs(fract(course.y) - 0.5));
	float tile = cell(floor(course) + seed * 63.0) - 0.5;
	base *= 1.0 + close * (0.16 * cos(course.x * 6.283) - 0.28 * lip + 0.24 * tile);
	return base * (1.0 + 0.30 * mottling(p / 2.9 + seed * 35.0));
}

vec3 terrace(vec2 p, float seed, float pixel) {
	float kind = fract(seed * 61.0);
	vec3 base = kind < 0.45 ? vec3(0.185, 0.172, 0.150) : (kind < 0.8 ? vec3(0.118, 0.118, 0.120) : vec3(0.27, 0.265, 0.25));
	vec2 grid = p / vec2(11.0, 8.0) + seed;
	float clear = 1.0 - smoothstep(0.35, 2.4, pixel);
	float plant = step(0.62, cell(floor(grid) + seed * 21.0)) * clear;
	vec2 at = (fract(grid) - 0.5) * vec2(11.0, 8.0);
	float shadow = box(at + vec2(0.45, 0.55), vec2(1.9, 1.3), vec2(0.3 + pixel));
	float unit = box(at, vec2(1.7, 1.1), vec2(0.05 + 0.5 * pixel));
	base *= 1.0 + 0.4 * mottling(p / 6.0 + seed * 17.0);
	base *= 1.0 - 0.55 * plant * shadow;
	return mix(base, vec3(0.34, 0.35, 0.355), plant * unit);
}

void street(vec2 uv, float pixel, vec3 view_position, vec3 normal, vec3 eye, mat4 to_world, out vec3 albedo, out float rough, out vec3 glow) {
	float wear = mottling(uv / 4.0) * (1.0 - smoothstep(1.5, 6.0, pixel));
	albedo = vec3(0.128, 0.128, 0.130) * (1.0 + 0.26 * wear);
	glow = vec3(0.0);
	float visibility = 1.0 - smoothstep(0.18, 1.5, pixel);
	float x = abs(uv.x);
	// Granite kerbs and pavements inside the carriageway's outer metre.
	float walk = radius >= 2.4 ? smoothstep(0.0, 0.12 + pixel, x - (radius - 1.35)) : 0.0;
	float slab = step(0.94, fract(uv.y / 1.1)) * (1.0 - smoothstep(0.05, 0.25, pixel));
	albedo = mix(albedo, vec3(0.225, 0.215, 0.195) * (1.0 + 0.3 * wear - 0.3 * slab), walk * (1.0 - smoothstep(1.2, 4.0, pixel)));
	if (radius >= 3.0) {
		float dash = 1.0 - smoothstep(0.06, 0.17, abs(x - 3.2));
		dash *= step(5.5, radius) * step(mod(uv.y, 9.0), 3.2);
		float center = (1.0 - smoothstep(0.05, 0.13, abs(x - 0.02))) * step(mod(uv.y, 7.0), 3.0) * step(4.0, radius);
		// Zebra crossings every city block.
		float along = mod(uv.y + 31.0, 118.0);
		float zebra = step(along, 4.0) * step(0.5, fract(uv.x / 1.0)) * (1.0 - walk);
		albedo = mix(albedo, vec3(0.62), max(max(dash, center), zebra) * visibility * 0.85);
	}
	albedo *= 1.0 - wetness * 0.35;
	rough = mix(0.89, 0.23 + wear * 0.15, wetness);
	if (night > 0.0 && radius >= 2.0) {
		// Match the lamp row in streets.gd: signed across, along in metres.
		float nearby = bulb_visibility(length(view_position));
		float y = mod(uv.y + 9.0, 76.0);
		float verge = (y < 38.0 ? 1.0 : -1.0) * (radius - mix(1.0, 0.6, nearby));
		vec2 delta = vec2(verge - uv.x, 19.0 - mod(y, 38.0));
		vec2 spread = delta / vec2(8.0, 10.0 + wetness * mix(7.0, 3.0, nearby));
		float pool = exp(-dot(spread, spread));
		pool *= 1.0 - nearby * smoothstep(13.0, 19.0, abs(delta.y));
		float glint = 0.0;
		if (wetness > 0.0) {
			vec2 dx = dFdx(uv);
			vec2 dy = dFdy(uv);
			float det = dx.x * dy.y - dy.x * dx.y;
			vec2 shift = vec2(delta.x * dy.y - delta.y * dy.x, delta.y * dx.x - delta.x * dx.y);
			shift *= sign(det) / max(abs(det), 0.000001);
			vec3 lamp = 6.0 * normal + dFdx(view_position) * shift.x + dFdy(view_position) * shift.y;
			glint = wetness * pow(max(0.0, dot(reflect(-eye, normal), normalize(lamp))), 25.0) * (1.0 + wear);
		}
		vec3 tint = mix(BAY_AMBER, vec3(1.0, 0.66, 0.33), nearby);
		glow = night * tint * (0.36 * (0.055 + pool) + pool * glint);
	}
}

void fragment() {
	float seed = abs(building.x);
	vec2 footprint = fwidth(UV);
	float pixel = max(footprint.x, footprint.y);
	bool tower = wall.a > 0.9;
	bool stone = wall.a > 0.65 && !tower;
	bool flats = wall.a > 0.4 && wall.a < 0.65;
	bool blind = wall.a < 0.1;
	ROUGHNESS = 0.89;

	if (seed == 0.0) {
		street(UV, pixel, VERTEX, NORMAL, VIEW, INV_VIEW_MATRIX, ALBEDO, ROUGHNESS, EMISSION);
	} else if (horizontal > 0.5) {
		vec3 finish;
		vec3 sky_view = photo(world.xz, clamp(log2(max(pixel, 0.01) / 1.6), 0.0, 6.0));
		float bright = dot(sky_view, vec3(0.3, 0.59, 0.11));
		if (stone) {
			finish = zinc(UV, seed, pixel);
			ROUGHNESS = 0.50;
			METALLIC = 0.22;
			// Skylights set flush in the upper slope.
			vec2 grid = UV / vec2(5.2, 3.1) + seed * 7.0;
			vec2 at = (fract(grid) - 0.5) * vec2(5.2, 3.1);
			float hatch = box(at, vec2(0.42, 0.62), vec2(0.04 + 0.5 * pixel)) * step(0.63, cell(floor(grid) + seed * 19.0));
			hatch *= 1.0 - smoothstep(0.4, 1.6, pixel);
			finish = mix(finish, vec3(0.045, 0.062, 0.080), hatch);
			ROUGHNESS = mix(ROUGHNESS, 0.12, hatch);
		} else if (wall.a > 0.1 && wall.a < 0.4) {
			finish = tiles(UV, seed, pixel);
		} else {
			finish = terrace(UV, seed, pixel);
		}
		// The survey photograph supplies each roof's own tone.
		vec3 hue = clamp(sky_view / max(bright, 0.02), vec3(0.72), vec3(1.4));
		finish *= mix(vec3(1.0), hue, stone ? 0.35 : 0.6) * mix(1.0, clamp(0.55 + 1.7 * bright, 0.6, 1.5), 0.55);
		ALBEDO = finish;
	} else if (blind) {
		// Rendered party walls: rain stains, old flues and patched plaster.
		float stain = smoothstep(-0.05, 0.4, mottling(vec2(UV.x / 1.7, UV.y / 9.0) + seed * 71.0));
		float flue = smoothstep(0.30, 0.0, abs(fract(UV.x / 5.3 + seed) - 0.5) * 5.3) * step(0.45, cell(vec2(floor(UV.x / 5.3 + seed), seed * 17.0)));
		vec3 paint = mix(wall.rgb * 0.86, vec3(0.36, 0.335, 0.29), 0.45);
		paint *= 1.0 + 0.35 * mottling(UV / 3.1 + seed * 13.0) - 0.22 * stain;
		paint *= 1.0 - 0.20 * flue * (1.0 - smoothstep(0.2, 1.2, pixel));
		ALBEDO = paint * (0.70 + 0.30 * smoothstep(0.0, building.y * 0.8, UV.y));
	} else {
		float height = max(building.y, 1.0); // Slivers would divide by zero.
		float office = tower ? smoothstep(30.0, 60.0, height) * step(0.34, fract(seed * 151.0)) : 0.0;
		float curtain = smoothstep(0.40, 0.75, fract(seed * 7.3)) * office;
		float storey = stone ? 3.1 : mix(2.85, 3.7, office);
		float floors = max(1.0, round(height / storey));
		vec2 pitch = vec2(stone ? 2.35 : mix(3.3, 2.4, office), height / floors);
		vec2 cells = UV / pitch;
		float level = floor(cells.y);
		vec2 at = (fract(cells) - vec2(0.5)) * pitch;
		vec2 keep = 1.0 - smoothstep(vec2(0.22), vec2(0.85), footprint / pitch);
		float detail = min(keep.x, keep.y);
		vec2 feather = vec2(0.03) + 0.55 * footprint;
		float room = cell(vec2(floor(cells.x), level) + seed * 93.0 + side);
		vec3 paint = tower ? mix(vec3(0.44, 0.42, 0.38), vec3(0.29, 0.30, 0.31), fract(seed * 397.0)) : wall.rgb;
		float grime = mottling(vec2(UV.x / 5.0, UV.y / 11.0) + seed * 35.0);
		paint *= 1.0 + 0.16 * grime;
		vec3 glass = mix(vec3(0.030, 0.038, 0.047), vec3(0.050, 0.095, 0.130), curtain);
		glass *= 0.65 + 0.9 * room;
		bool attic = stone && horizontal > 0.05;
		bool shop = stone && level < 1.0;
		bool balcony = stone && !attic && (level == 2.0 || level == floors - 2.0);
		vec3 finish = paint;
		float windows;
		float shine = 0.0;
		if (attic) {
			// Dormers: a pale hood around each window in the zinc slope.
			finish = zinc(UV, seed, pixel) * 0.86;
			vec2 spot = at + vec2(0.0, 0.12);
			float hood = box(spot, vec2(0.66, 0.98), feather);
			float cap = box(spot - vec2(0.0, 1.02), vec2(0.80, 0.11), feather);
			float dark = box(spot + vec2(-0.22, 0.16), vec2(0.86, 1.10), feather + 0.1);
			windows = box(spot + vec2(0.0, 0.08), vec2(0.46, 0.80), feather);
			finish *= 1.0 - 0.45 * dark * detail;
			finish = mix(finish, paint * 0.70, hood * detail);
			finish = mix(finish, vec3(0.19, 0.205, 0.22), cap * detail);
			finish = mix(finish, mix(finish, paint, 0.30), 1.0 - detail);
			windows = mix(0.20, windows, detail);
			ROUGHNESS = 0.55;
		} else if (stone) {
			float frame;
			if (shop) {
				// Shopfronts under coloured awnings, between stone piers.
				vec2 bay = vec2(UV.x / 4.7, 0.0);
				float trade = cell(vec2(floor(bay.x), seed * 57.0));
				vec2 spot = vec2((fract(bay.x) - 0.5) * 4.7, UV.y - 1.45);
				windows = box(spot, vec2(1.95, 1.18), feather);
				const vec3 AWNINGS[6] = { vec3(0.27, 0.030, 0.028), vec3(0.030, 0.105, 0.060), vec3(0.030, 0.055, 0.135),
						vec3(0.115, 0.085, 0.050), vec3(0.055, 0.050, 0.048), vec3(0.42, 0.33, 0.20) };
				vec3 cloth = AWNINGS[int(trade * 5.99)];
				float front = box(spot - vec2(0.0, 1.22), vec2(2.05, 0.30), feather) * step(0.26, trade);
				float near = 1.0 - smoothstep(0.25, 1.2, pixel);
				finish = mix(paint * 0.92, cloth, front * mix(0.55, 1.0, near));
				windows = mix(0.42, windows, keep.x) * (1.0 - front) * step(0.0, UV.y);
				float joint = smoothstep(0.42, 0.5, abs(fract(UV.y / 0.52) - 0.5));
				finish *= 1.0 - 0.22 * joint * (1.0 - smoothstep(0.04, 0.2, pixel)) * (1.0 - windows);
			} else {
				float tall = level == 1.0 || level == floors - 1.0 ? 0.88 : 1.08;
				vec2 spot = at + vec2(0.0, 0.16);
				windows = box(spot, vec2(0.56, tall), feather);
				frame = box(spot, vec2(0.76, tall + 0.20), feather) - windows;
				// Moulded surrounds, a lintel shadow and pale shutters.
				finish *= 1.0 + 0.15 * frame * detail;
				finish *= 1.0 - 0.50 * box(spot - vec2(0.0, tall - 0.08), vec2(0.56, 0.14), feather) * detail;
				float leaf = box(vec2(abs(spot.x) - 0.84, spot.y), vec2(0.25, tall), feather);
				finish = mix(finish, vec3(0.50, 0.49, 0.45), leaf * detail * step(0.62, cell(vec2(seed * 31.0, floor(cells.x)))) * 0.8);
				float sash = 1.0 - smoothstep(0.02, 0.05 + 0.4 * pixel, min(abs(spot.x), abs(abs(spot.y - 0.2) - 0.38)));
				glass = mix(glass, vec3(0.42, 0.40, 0.36), sash * (1.0 - smoothstep(0.05, 0.28, pixel)));
				windows = mix(0.36, windows, detail);
				float string_course = smoothstep(0.5 * pitch.y - 0.22 - footprint.y, 0.5 * pitch.y, abs(at.y));
				finish *= 1.0 - 0.17 * string_course * keep.y;
			}
			// Cornice under the mansard and the shadow it throws.
			float drop = (floors - 1.0) * pitch.y - UV.y;
			finish *= 1.0 + 0.20 * (1.0 - smoothstep(0.30, 0.42 + footprint.y, drop));
			finish *= 1.0 - 0.42 * smoothstep(0.30, 0.45, drop) * (1.0 - smoothstep(0.55, 1.6, drop)) * keep.y;
		} else {
			// Post-war flats and towers: ribbon balconies or a plain grid.
			float recess = flats || (tower && office == 0.0) ? step(0.42, fract(seed * 263.0)) : 0.0;
			vec2 half_size = mix(vec2(0.24 + 0.09 * seed, 0.27), vec2(0.40, 0.34), max(office, recess)) * pitch;
			half_size = mix(half_size, vec2(0.485, 0.44) * pitch, curtain);
			if (!flats && !tower) { half_size = vec2(0.50, 0.66); pitch = vec2(3.3, height / floors); }
			windows = box(at, half_size, feather);
			vec2 cover = 2.0 * half_size / pitch;
			windows = mix(cover.x * cover.y, windows, detail) * step(0.0, UV.y) * step(2.4, height);
			float rail = recess * box(at + vec2(0.0, pitch.y * 0.24), vec2(pitch.x * 0.5, 0.52), feather) * step(1.0, cells.y);
			vec3 panel = mix(paint * 1.18, vec3(0.22, 0.27, 0.29), step(0.66, fract(seed * 877.0)));
			finish = mix(finish, panel, rail * keep.y);
			windows *= 1.0 - rail * keep.y;
			finish *= 1.0 - 0.26 * smoothstep(0.42, 0.49, abs(at.y) / pitch.y) * keep.y;
		}
		float fresnel = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 4.0);
		glass += vec3(0.10, 0.145, 0.19) * (fresnel + 0.16);
		ALBEDO = mix(finish, glass, windows);
		if (balcony) {
			// Running wrought-iron balconies on the second and fifth floors.
			float rise = UV.y - level * pitch.y;
			float bars = mix(0.45, step(0.52, fract(UV.x / 0.16)), 1.0 - smoothstep(0.02, 0.09, pixel));
			float rail = 1.0 - smoothstep(0.02, 0.05 + footprint.y, abs(rise - 0.98));
			float lace = max(rail, bars * step(rise, 0.98)) * step(0.12, rise);
			ALBEDO = mix(ALBEDO, vec3(0.022, 0.024, 0.026), 0.74 * lace * keep.y);
			ALBEDO *= 1.0 - 0.33 * smoothstep(-0.75, -0.25, rise - pitch.y) * keep.y;
		}
		ALBEDO *= 0.62 + 0.38 * smoothstep(0.0, min(height * 0.8, 24.0), UV.y);
		ROUGHNESS = mix(ROUGHNESS, 0.24 - 0.12 * curtain, windows);
		METALLIC = windows * (0.12 + 0.36 * curtain);

		float late = hour < 6.0 ? 1.0 : smoothstep(20.0, 24.0, hour);
		float occupied = mix(0.50 - 0.26 * late, 0.50 - 0.36 * late, office);
		float lit = smoothstep(0.97 - occupied, 1.03 - occupied, room);
		vec3 light = mix(mix(vec3(1.35, 0.66, 0.25), vec3(1.15, 0.86, 0.55), step(0.7, fract(room * 13.0))), vec3(0.95, 0.96, 0.92), office);
		float average = occupied * 0.55;
		if (shop) {
			lit = 0.85;
			average = 0.8;
			light = vec3(1.55, 0.90, 0.42);
		}
		if (office > 0.0) {
			float band = cell(vec2(seed * 43.0, floor(cells.y / 3.0)));
			average *= 0.25 + 1.3 * band;
		}
		EMISSION = light * mix(average, lit, detail) * windows * night * (0.38 + 0.30 * office);
		// Street lamps wash the lower storeys of every front.
		EMISSION += finish * vec3(1.0, 0.60, 0.27) * night * 0.42 * exp(-max(UV.y, 0.0) / 5.5) * (1.0 - office);
	}
	if (seed != 0.0) {
		ALBEDO *= 1.0 - 0.18 * wetness;
		haze_land(length((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xz - CAMERA_POSITION_WORLD.xz), ALBEDO, EMISSION, SPECULAR);
	}
}
