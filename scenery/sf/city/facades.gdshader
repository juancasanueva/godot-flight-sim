shader_type spatial;
render_mode cull_disabled;
// Walls and roofs around the Bay. Vertex colour is the finish; its alpha
// holds the kind of building (see styles.gd) and whether the wall faces a
// street: (2 * kind + front) / 15. UV is in metres, UV2 a random identity,
// negative above another roof, and the height.

#include "res://sky/horizon.gdshaderinc"
#include "res://scenery/nyc/city/panes.gdshaderinc"
#include "res://scenery/sf/city/walls.gdshaderinc"

uniform float night = 0.0;
uniform float hour = 12.0;
uniform float wetness = 0.0;
uniform sampler2D bay : source_color, filter_linear_mipmap, repeat_disable;
uniform vec2 gate_uv;
uniform float span;

varying flat vec2 building;
varying flat vec3 facing;
varying flat vec4 wall;
varying vec3 world;

void vertex() {
	// Extend only the buried foot of a long tower wall over dips.
	if (UV2.y >= 40.0 && NORMAL.y < 0.5 && UV.y < 0.0) {
		VERTEX.y -= 6.0;
		UV.y -= 6.0;
	}
	// Building parts can share a face. A stable depth priority keeps one in front.
	vec3 eye = transpose(mat3(MODELVIEW_MATRIX)) * (-MODELVIEW_MATRIX[3].xyz);
	VERTEX += (eye - VERTEX) * (0.00005 * abs(UV2.x));
	// A sliver without height would divide by zero, and one NaN lights up the bloom.
	building = vec2(UV2.x, max(UV2.y, 1.0));
	facing = NORMAL;
	wall = COLOR;
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

vec3 brickwork(vec3 paint, vec2 p, float seed, float pixel) {
	vec2 course = p / vec2(0.44, 0.15);
	course.x += 0.5 * mod(floor(course.y), 2.0);
	vec2 seam = abs(fract(course) - 0.5);
	float close = 1.0 - smoothstep(0.02, 0.13, pixel);
	float joint = max(smoothstep(0.42, 0.5, seam.x), smoothstep(0.34, 0.5, seam.y));
	float tone = cell(floor(course) + seed * 91.0) - 0.5;
	return paint * (1.0 + close * (0.42 * tone - 0.10)) + close * joint * 0.05;
}

vec3 shingles(vec2 p, float seed, float pixel) {
	float kind = fract(seed * 61.0);
	float tone = fract(seed * 397.0);
	vec3 base = mix(vec3(0.105, 0.105, 0.108), vec3(0.215, 0.212, 0.205), tone);
	if (kind > 0.40) { base = mix(vec3(0.130, 0.092, 0.068), vec3(0.235, 0.182, 0.138), tone); }
	if (kind > 0.84) { base = mix(vec3(0.270, 0.115, 0.065), vec3(0.200, 0.098, 0.062), tone); }
	vec2 course = p / vec2(0.34, 0.24);
	course.x += 0.5 * mod(floor(course.y), 2.0);
	float close = 1.0 - smoothstep(0.05, 0.32, pixel);
	float lip = smoothstep(0.34, 0.5, abs(fract(course.y) - 0.5));
	base *= 1.0 + close * (0.40 * (cell(floor(course) + seed * 63.0) - 0.5) - 0.26 * lip);
	return base * (1.0 + 0.34 * mottling(p / 2.9 + seed * 35.0));
}

// White membranes, silver and tan coatings, tar and gravel, a few decks.
vec3 flat_roof(vec2 p, float seed, float pixel, out float shine) {
	float kind = fract(seed * 61.0);
	float tone = fract(seed * 397.0);
	vec3 base = mix(vec3(0.44, 0.435, 0.42), vec3(0.58, 0.575, 0.555), tone);
	shine = 0.0;
	if (kind > 0.30) { base = mix(vec3(0.290, 0.290, 0.290), vec3(0.41, 0.41, 0.405), tone); shine = 0.18; }
	if (kind > 0.56) { base = mix(vec3(0.270, 0.235, 0.185), vec3(0.37, 0.33, 0.27), tone); shine = 0.0; }
	if (kind > 0.80) { base = mix(vec3(0.105, 0.102, 0.098), vec3(0.175, 0.168, 0.155), tone); }
	vec2 sheet = p / vec2(1.05, 11.0) + seed;
	float close = 1.0 - smoothstep(0.08, 0.6, pixel);
	float seam = smoothstep(0.44, 0.5, abs(fract(sheet.x) - 0.5));
	base *= 1.0 + close * (0.14 * (cell(floor(sheet)) - 0.5) - 0.18 * seam);
	float pond = smoothstep(0.10, 0.34, mottling(p / 5.3 + seed * 17.0));
	float patchy = step(0.84, cell(floor(p / vec2(3.7, 2.6) + seed * 9.0)));
	base *= 1.0 + 0.26 * mottling(p / 2.1 + seed * 53.0) - 0.24 * pond;
	base = mix(base, vec3(0.085), 0.45 * patchy * (1.0 - smoothstep(0.5, 2.5, pixel)));
	// Skylights with a raised curb.
	vec2 grid = p / vec2(6.4, 5.6) + seed * 7.0;
	vec2 at = (fract(grid) - 0.5) * vec2(6.4, 5.6);
	float light = step(0.72, cell(floor(grid) + seed * 21.0)) * (1.0 - smoothstep(0.35, 1.8, pixel));
	base *= 1.0 - 0.45 * light * box(at + vec2(0.18, 0.22), vec2(0.62, 0.92), vec2(0.12 + pixel));
	base = mix(base, vec3(0.46), light * box(at, vec2(0.56, 0.86), vec2(0.03 + 0.5 * pixel)));
	return mix(base, vec3(0.060, 0.082, 0.098), light * box(at, vec2(0.42, 0.72), vec2(0.03 + 0.5 * pixel)));
}

void fragment() {
	float seed = abs(building.x);
	vec2 footprint = fwidth(UV);
	float pixel = max(footprint.x, footprint.y);
	int code = int(round(wall.a * 15.0));
	int kind = code / 2;
	float front = float(code % 2);
	ROUGHNESS = 0.89;

	if (facing.y > 0.2) {
		vec3 finish;
		if (kind == HOUSE) {
			finish = shingles(UV, seed, pixel);
		} else {
			float shine;
			finish = flat_roof(UV, seed, pixel, shine);
			METALLIC = shine;
			ROUGHNESS = 0.89 - shine;
		}
		// The survey photograph lends each neighbourhood its cast.
		vec3 sky_view = textureLod(bay, world.xz / span + gate_uv, 0.0).rgb;
		float bright = dot(sky_view, vec3(0.3, 0.59, 0.11));
		vec3 hue = clamp(sky_view / max(bright, 0.02), vec3(0.80), vec3(1.25));
		ALBEDO = finish * mix(vec3(1.0), hue, 0.5);
	} else if (!FRONT_FACING || kind == BLIND) {
		// Lot-line walls and the backs of parapets: painted boards or stucco.
		vec3 paint = wall.rgb * mix(0.86, 0.74, fract(seed * 19.0));
		float stain = smoothstep(-0.05, 0.4, mottling(vec2(UV.x / 1.9, UV.y / 9.0) + seed * 71.0));
		paint = boards(paint, UV, seed, pixel) * (1.0 - 0.16 * stain);
		ALBEDO = paint * (0.66 + 0.34 * smoothstep(0.0, building.y * 0.8, UV.y));
		EMISSION = paint * vec3(1.0, 0.62, 0.30) * night * 0.14 * exp(-max(UV.y, 0.0) / 6.0);
	} else {
		float height = building.y;
		float grounded = step(0.0, building.x);
		float grand = smoothstep(42.0, 60.0, height);
		float variety = fract(seed * 263.0);
		float storey = storey_of(kind);
		float bay_width = 2.6;
		switch (kind) {
			case HOUSE: bay_width = 2.9; break;
			case VICTORIAN: bay_width = 2.05; break;
			case STUCCO: bay_width = 2.9 + 0.5 * variety; break;
			case MASONRY: bay_width = 2.4 + 0.5 * variety; break;
			case GLASS: bay_width = 1.5; break;
			case CONCRETE: bay_width = 2.9 + 1.1 * variety; break;
			case LOFT: bay_width = 3.4 + 0.8 * variety; break;
		}
		float floors = max(1.0, round(height / storey));
		vec2 pitch = vec2(bay_width, height / floors);
		vec2 cells = UV / pitch;
		float level = floor(cells.y);
		vec2 at = (fract(cells) - vec2(0.5)) * pitch;
		vec2 keep = 1.0 - smoothstep(vec2(0.22), vec2(0.85), footprint / pitch);
		float detail = min(keep.x, keep.y);
		vec2 feather = vec2(0.03) + 0.55 * footprint;
		float side = dot(facing.xz, vec2(17.0, 29.0));
		float room = cell(vec2(floor(cells.x), level) + seed * 93.0 + side);
		float near = 1.0 - smoothstep(0.10, 0.55, pixel);
		vec3 paint = wall.rgb * (1.0 + 0.14 * mottling(vec2(UV.x / 5.0, UV.y / 11.0) + seed * 35.0));
		vec3 stone = mix(wall.rgb, vec3(0.50, 0.46, 0.38), 0.55);
		vec3 finish = paint;
		vec3 glass = vec3(0.024, 0.032, 0.040) * (0.6 + 0.9 * room);
		vec3 trim = trim_of(wall.rgb, seed);
		float drop = height - UV.y;
		float windows = 0.0;
		float cover = 0.3;
		float office = 0.0;
		float shop = 0.0;
		float mirror = 0.10;
		float ground_floor = (1.0 - step(1.0, cells.y)) * grounded;

		if (kind == GLASS) {
			float style = fract(seed * 877.0);
			office = step(0.34, fract(seed * 151.0));
			float slab = style < 0.55 ? 0.20 : (style < 0.8 ? 0.36 : 0.09);
			vec2 half_size = vec2(0.5 * pitch.x - (style > 0.8 ? 0.16 : 0.05), pitch.y * (0.5 - 0.5 * slab));
			float pane = box(at + vec2(0.0, pitch.y * 0.5 * slab), half_size, feather);
			cover = 1.0 - slab;
			windows = mix(cover, pane, detail);
			vec3 spandrel = mix(wall.rgb * 1.9 + 0.015, wall.rgb * 0.7, step(0.5, fract(seed * 31.0)));
			vec3 frame = style > 0.8 ? vec3(0.50, 0.50, 0.49) : spandrel;
			finish = mix(spandrel, frame, smoothstep(half_size.x - 0.02, half_size.x + 0.02, abs(at.x)) * keep.x);
			// Residential towers hang glazed balconies in stacks.
			float stack = (1.0 - office) * step(0.62, cell(vec2(floor(UV.x / 6.0), seed * 91.0)));
			float parapet = stack * box(at + vec2(0.0, pitch.y * 0.5 - 0.55), vec2(pitch.x, 0.55), feather);
			finish *= 1.0 - 0.35 * stack * keep.y;
			glass = wall.rgb * (0.55 + 0.5 * room) * (1.0 - 0.3 * stack);
			glass = mix(glass, vec3(0.20, 0.24, 0.25), 0.5 * parapet * keep.y);
			float plant = step(60.0, height) * step(abs(mod(level + floor(seed * 13.0), 27.0) - 13.0), 0.6);
			plant = max(plant, step(90.0, height) * step(drop, 4.0));
			finish = mix(finish, wall.rgb * 1.1 + 0.02, plant);
			windows *= 1.0 - 0.8 * plant;
			mirror = 0.42;
			ROUGHNESS = 0.4;
			METALLIC = 0.35;
		} else if (kind == MASONRY) {
			office = step(0.42, fract(seed * 151.0)) * max(grand, step(18.0, height) * 0.7);
			float deco = grand * step(0.35, fract(seed * 877.0));
			float brick = step(wall.g * 1.75, wall.r);
			vec2 half_size = vec2(0.50 + 0.10 * deco, 0.29 * pitch.y);
			vec2 spot = at + vec2(0.0, 0.05);
			if (brick > 0.5) { finish = brickwork(finish, UV, seed, pixel); }
			windows = window(spot, half_size, feather, mix(stone, trim, 0.35), room, near, detail, true, finish, glass);
			cover = 4.0 * half_size.x * half_size.y / (pitch.x * pitch.y);
			float channel = box(vec2(spot.x, 0.0), vec2(half_size.x + 0.10, 1.0), feather) * deco;
			finish = mix(finish, mix(paint * 0.62, vec3(0.085, 0.072, 0.056), step(0.55, fract(seed * 1451.0))),
					channel * mix(0.42, 1.0, keep.x) * keep.x);
			float belt = line(UV.y - pitch.y * (1.0 + step(18.0, height)), 0.16, footprint.y) * keep.y;
			finish = mix(finish, stone, belt * 0.8);
			float base = 1.0 - smoothstep(-footprint.y, footprint.y, UV.y - min(8.5, height * 0.3));
			finish = mix(finish, stone * 1.06, base * 0.7 * grounded);
			float crown = 1.0 - smoothstep(-footprint.y, footprint.y, drop - (1.1 + 1.6 * grand));
			float dentil = mix(0.5, step(0.5, fract(UV.x / 0.9)), 1.0 - smoothstep(0.1, 0.5, footprint.x));
			finish = mix(finish, stone * (0.86 + 0.34 * dentil), crown);
			windows *= 1.0 - crown;
			finish *= 1.0 - 0.32 * line(drop - 1.4 - 1.6 * grand, 0.22, 0.2 + footprint.y);
			shop = ground_floor * step(0.30, fract(seed * 2203.0)) * step(8.0, height) * max(front, step(28.0, height));
		} else if (kind == VICTORIAN) {
			vec2 half_size = vec2(0.42, 0.30 * pitch.y);
			vec2 spot = at - vec2(0.0, 0.05);
			finish = boards(finish, UV, seed, pixel);
			// Rear and side walls keep fewer, plainer windows.
			float present = max(front, step(0.42, cell(vec2(floor(cells.x), seed * 57.0) + side)));
			windows = window(spot, half_size, feather, trim, room, near, detail * present, true, finish, glass) * present;
			cover = 4.0 * half_size.x * half_size.y / (pitch.x * pitch.y);
			// Mouldings at each floor, and corner boards.
			finish = mix(finish, trim, front * 0.85 * line(abs(at.y) - 0.5 * pitch.y, 0.09, footprint.y) * keep.y * step(1.0, cells.y + 0.5));
			float cap = (1.0 - smoothstep(0.92, 0.98 + footprint.y, drop)) * front;
			finish = mix(finish, trim, cap);
			windows *= 1.0 - cap;
			shop = ground_floor * front * step(0.80, fract(seed * 2203.0)) * step(8.0, height);
		} else if (kind == STUCCO) {
			vec2 half_size = vec2(0.72 + 0.35 * step(0.6, variety), 0.62);
			vec2 spot = at - vec2(0.0, 0.08);
			finish *= 1.0 + 0.10 * mottling(UV / 0.7 + seed * 9.0) * near;
			float present = max(front, step(0.38, cell(vec2(floor(cells.x), seed * 57.0) + side)));
			windows = window(spot, half_size, feather, mix(trim, wall.rgb, 0.45), room, near, detail * present, false, finish, glass) * present;
			cover = 4.0 * half_size.x * half_size.y / (pitch.x * pitch.y);
			finish = mix(finish, trim, front * 0.7 * line(drop - 0.45, 0.10, footprint.y));
			shop = ground_floor * front * step(0.88, fract(seed * 2203.0)) * step(7.0, height);
		} else if (kind == CONCRETE) {
			// Post-war slabs: ribbon windows, punched grids or balconies.
			office = step(0.5, fract(seed * 151.0));
			float ribbon = step(0.55, variety);
			vec2 half_size = mix(vec2(pitch.x * 0.34, 0.80), vec2(pitch.x * 0.49, 0.72), ribbon);
			windows = box(at, half_size, feather);
			cover = 4.0 * half_size.x * half_size.y / (pitch.x * pitch.y);
			finish *= 1.0 - 0.20 * ribbon * line(abs(at.y) - 0.72, 0.06, footprint.y) * keep.y;
			float sash = 1.0 - smoothstep(0.03, 0.06 + 0.4 * pixel, abs(abs(at.x) - half_size.x * 0.34));
			glass = mix(glass, vec3(0.34), sash * near * 0.7);
			float fin = step(0.62, fract(seed * 97.0)) * line(abs(at.x) - 0.5 * pitch.x, 0.16, footprint.x) * keep.x;
			finish *= 1.0 + 0.22 * fin;
			float balcony = step(0.62, fract(seed * 389.0)) * step(18.0, height) * (1.0 - office);
			float column = step(0.55, fract(cells.x * 0.5 + seed));
			float parapet = balcony * column * box(at + vec2(0.0, pitch.y * 0.5 - 0.55), vec2(pitch.x * 0.5, 0.55), feather) * step(1.0, cells.y);
			finish = mix(finish, mix(vec3(0.50, 0.49, 0.46), wall.rgb * 1.2, 0.5), parapet * keep.y);
			windows *= 1.0 - parapet * keep.y;
			finish *= 1.0 - 0.30 * balcony * column * smoothstep(0.30, 0.47, at.y / pitch.y) * keep.y;
			shop = ground_floor * step(0.55, fract(seed * 2203.0)) * step(8.0, height) * max(front, step(28.0, height));
		} else if (kind == LOFT) {
			float brick = step(wall.g * 1.7, wall.r);
			vec2 half_size = vec2(pitch.x * 0.37, pitch.y * 0.31);
			// Sheds are blank apart from a high strip and their doors.
			float shed = 1.0 - step(9.5, height);
			if (shed > 0.5) { half_size = vec2(pitch.x * 0.30, 0.42); }
			windows = box(at - vec2(0.0, shed * pitch.y * 0.22), half_size, feather);
			windows *= mix(1.0, step(0.45, cell(vec2(floor(cells.x * 0.5), seed * 57.0) + side)), shed);
			cover = 4.0 * half_size.x * half_size.y / (pitch.x * pitch.y) * mix(1.0, 0.5, shed);
			if (brick > 0.5) { finish = brickwork(finish, UV, seed, pixel); }
			else if (shed > 0.5 && variety > 0.5) {
				float rib = mix(0.5, step(0.5, fract(UV.x / 0.36)), 1.0 - smoothstep(0.05, 0.2, footprint.x));
				finish *= 0.90 + 0.16 * rib;
			}
			vec2 bars = abs(fract(at / vec2(0.62, 0.70) + 0.5) - 0.5);
			float mullion = smoothstep(0.44, 0.47, max(bars.x, bars.y)) * (1.0 - smoothstep(0.03, 0.14, pixel));
			glass = mix(glass, vec3(0.10, 0.11, 0.105), mullion);
			finish = mix(finish, stone, 0.6 * line(abs(at.y) - 0.5 * pitch.y, 0.12, footprint.y) * keep.y * (1.0 - shed));
			float door = ground_floor * shed * box(vec2((fract(UV.x / 11.0 + seed) - 0.5) * 11.0, UV.y - 1.9), vec2(1.7, 1.9), feather);
			finish = mix(finish, wall.rgb * 0.45, door * keep.x);
			windows *= 1.0 - door;
			shop = ground_floor * front * step(0.62, fract(seed * 2203.0)) * step(9.0, height);
		} else {
			vec2 half_size = vec2(0.52, 0.62);
			finish = boards(finish, UV, seed, pixel);
			// Nothing in the point of the gable.
			float present = step(0.30, cell(vec2(floor(cells.x), seed * 57.0) + side)) * step(1.2 + 0.5 * pitch.y, height - (level + 0.5) * pitch.y);
			windows = window(at, half_size, feather, trim, room, near, detail * present, true, finish, glass) * present;
			cover = 0.12;
		}

		// Garage doors and stoops on the residential fronts.
		if (front > 0.5 && ground_floor > 0.0 && shop == 0.0 && (kind == VICTORIAN || kind == STUCCO || kind == HOUSE) && height > 5.0) {
			float lot = 7.6;
			vec2 spot = vec2((fract(UV.x / lot) - 0.5) * lot, UV.y);
			float flip = fract(seed * 311.0) < 0.5 ? 1.0 : -1.0;
			float garage = box(spot - vec2(1.25 * flip, 1.12), vec2(1.32, 1.12), feather);
			float panel = smoothstep(0.42, 0.5, abs(fract(UV.y / 0.56) - 0.5)) * near;
			vec3 leaf = mix(vec3(0.52, 0.50, 0.46), wall.rgb * 0.5, step(0.45, fract(seed * 617.0)));
			float door = box(spot - vec2(-2.1 * flip, 1.35), vec2(0.62, 1.35), feather);
			float strength = keep.x;
			windows *= 1.0 - strength;
			finish = mix(finish, leaf * (1.0 - 0.3 * panel), garage * strength);
			finish = mix(finish, mix(vec3(0.055, 0.045, 0.040), wall.bgr * 0.35, step(0.6, fract(seed * 71.0))), door * strength);
		}

		vec3 trade = vec3(0.0);
		if (shop > 0.0) {
			// Shopfronts, lobbies, awnings and signs along the pavement.
			float front_width = 6.2;
			float unit = floor(UV.x / front_width);
			float pick = cell(vec2(unit, seed * 57.0));
			vec2 spot = vec2((fract(UV.x / front_width) - 0.5) * front_width, UV.y);
			float window_band = box(spot - vec2(0.0, 1.45), vec2(2.75, 1.15), feather);
			float board = box(spot - vec2(0.0, 2.95), vec2(2.9, 0.34), feather) * step(0.30, pick);
			const vec3 SIGNS[8] = { vec3(0.42, 0.035, 0.030), vec3(0.030, 0.12, 0.070), vec3(0.035, 0.075, 0.24), vec3(0.50, 0.30, 0.035),
					vec3(0.045), vec3(0.48, 0.46, 0.42), vec3(0.26, 0.055, 0.14), vec3(0.050, 0.18, 0.21) };
			trade = SIGNS[int(fract(pick * 31.0) * 7.99)];
			float strength = mix(0.45, 1.0, keep.x);
			finish = mix(mix(finish, stone * 0.8, 0.5), trade, board * strength * step(UV.y, 3.5));
			windows = mix(0.42, window_band, keep.x) * step(0.0, UV.y) * (1.0 - board);
			cover = 0.42;
			room = 0.4 + 0.6 * pick;
			trade *= board;
		} else if (kind != GLASS) {
			windows = mix(cover, windows, detail) * step(0.0, UV.y) * step(2.4, height);
			if (kind != HOUSE) { windows *= smoothstep(0.7, 1.0, drop); }
		}
		if (kind != HOUSE) { finish = mix(finish, mix(wall.rgb, vec3(0.50, 0.48, 0.44), 0.6), 0.7 * line(drop, 0.14, footprint.y)); }

		float facing_ratio = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
		float fresnel = mirror + (1.0 - mirror) * pow(1.0 - facing_ratio, 4.0);
		vec3 ray = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, NORMAL), 0.0)).xyz;
		// Panes never hang perfectly true, so reflections break up between them.
		ray += (vec3(cell(vec2(room, 1.7)), cell(vec2(room, 5.1)), cell(vec2(room, 9.3))) - 0.5) * 0.05 * detail;
		vec3 mirror_light = mirrored(normalize(ray), world) * fresnel * windows * (1.0 - night);
		if (kind == GLASS) { mirror_light *= mix(vec3(1.0), wall.rgb * 6.0 + 0.45, 0.45); }

		ALBEDO = mix(finish, glass, windows);
		float shade = 0.64 + 0.36 * max(1.0 - grounded, smoothstep(0.0, min(height * 0.8, 34.0), UV.y));
		ALBEDO *= shade;
		ROUGHNESS = mix(ROUGHNESS, kind == GLASS ? 0.08 : 0.18, windows);
		METALLIC = mix(METALLIC, kind == GLASS ? 0.25 : 0.05, windows);

		float late = hour < 6.0 ? 1.0 : smoothstep(20.0, 24.0, hour);
		float occupied = mix(occupancy(hour), 0.52 - 0.34 * late, office);
		float story = cell(vec2(seed * 43.0, level));
		occupied *= mix(1.0, 0.25 + 1.5 * story, office);
		float lit = smoothstep(0.97 - occupied, 1.03 - occupied, room);
		vec3 light = lamps(room, seed);
		light = mix(light, mix(vec3(1.0, 0.93, 0.78), vec3(0.80, 0.93, 1.0), step(0.6, fract(seed * 71.0))) * (0.55 + 0.9 * fract(room * 41.0)), office);
		float average = occupied * mix(0.36, 0.52, office);
		if (shop > 0.0) {
			lit = 0.9;
			average = 0.85;
			light = mix(vec3(1.60, 1.02, 0.52), vec3(1.25, 1.22, 1.10), step(0.5, fract(room * 7.0)));
		}
		EMISSION = light * mix(average, lit, detail) * windows * night * (0.34 + 0.16 * office);
		EMISSION += trade * night * 1.9;
		EMISSION += finish * vec3(1.0, 0.64, 0.32) * night * 0.42 * grounded * exp(-max(UV.y, 0.0) / 6.5);
		float beacon = step(110.0, height + world.y * 0.25) * step(0.55, fract(seed * 3301.0)) * step(35.0, height);
		vec3 flood = mix(vec3(1.0, 0.80, 0.52), vec3(0.72, 0.84, 1.0), step(0.7, fract(seed * 5501.0)));
		EMISSION += (finish + 0.04) * flood * night * beacon * 1.15 * exp(-max(drop, 0.0) / 9.0) * (kind == GLASS ? 0.35 : 1.0);
		EMISSION += mirror_light * shade;
	}
	ALBEDO *= 1.0 - 0.18 * wetness;
	haze_land(length(world.xz - CAMERA_POSITION_WORLD.xz), ALBEDO, EMISSION, SPECULAR);
}
