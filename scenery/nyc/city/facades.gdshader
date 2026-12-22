shader_type spatial;
render_mode cull_disabled;
// New York streets, walls and roofs. Vertex colour is the wall's finish and
// its alpha the kind of building (see styles.gd). UV is in metres, UV2 holds
// a random identity, negative above another roof, and the height.

#include "res://scenery/world/streetlight.gdshaderinc"
#include "res://sky/horizon.gdshaderinc"
#include "res://scenery/nyc/city/panes.gdshaderinc"

uniform float night = 0.0;
uniform float hour = 12.0;
uniform float wetness = 0.0;
uniform sampler2D region : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D core_photo : source_color, filter_linear_mipmap, repeat_disable;
uniform vec2 origin;
uniform vec2 span;
uniform vec2 core_origin;
uniform vec2 core_size;
uniform vec2 tile_span;

const int BLIND = 0;
const int HOUSE = 1;
const int ROW = 2;
const int BRICK = 3;
const int MASONRY = 4;
const int GLASS = 5;
const int SLAB = 6;
const int LOFT = 7;

varying flat vec2 building;
varying flat vec3 facing;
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
		// Building parts can share a face. A stable depth priority keeps one in front.
		vec3 eye = transpose(mat3(MODELVIEW_MATRIX)) * (-MODELVIEW_MATRIX[3].xyz);
		VERTEX += (eye - VERTEX) * (0.00005 * abs(UV2.x));
	}
	building = UV2;
	facing = NORMAL;
	radius = UV2.x == 0.0 && UV2.y > 0.0 ? UV2.y : abs(UV.x);
	wall = COLOR;
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float mottling(vec2 p) {
	vec2 at = floor(p);
	vec2 blend = smoothstep(vec2(0.0), vec2(1.0), fract(p));
	float a = mix(cell(at), cell(at + vec2(1.0, 0.0)), blend.x);
	float b = mix(cell(at + vec2(0.0, 1.0)), cell(at + 1.0), blend.x);
	return mix(a, b, blend.y) - 0.5;
}

float line(float d, float half_width, float feather) {
	return 1.0 - smoothstep(half_width, half_width + feather, abs(d));
}

vec3 photo(vec2 p, float lod) {
	vec2 uv = (p - origin) / span;
	vec3 aerial = textureLod(region, uv, max(0.0, lod - 1.0)).rgb;
	vec2 inset = (uv * tile_span - core_origin) / core_size;
	vec2 edge = min(inset, 1.0 - inset) * core_size;
	return mix(aerial, textureLod(core_photo, inset, lod + 1.0).rgb, smoothstep(0.0, 0.2, min(edge.x, edge.y)));
}

vec3 brickwork(vec3 paint, vec2 p, float seed, float pixel) {
	vec2 course = p / vec2(0.44, 0.15);
	course.x += 0.5 * mod(floor(course.y), 2.0);
	vec2 seam = abs(fract(course) - 0.5);
	float close = 1.0 - smoothstep(0.02, 0.13, pixel);
	float joint = max(smoothstep(0.42, 0.5, seam.x), smoothstep(0.34, 0.5, seam.y));
	float tone = cell(floor(course) + seed * 91.0) - 0.5;
	return paint * (1.0 + close * (0.42 * tone - 0.10)) + close * joint * 0.06;
}

// Three-tab asphalt shingles, with the odd slate or painted metal roof.
vec3 shingles(vec2 p, float seed, float pixel) {
	float kind = fract(seed * 61.0);
	float tone = fract(seed * 397.0);
	vec3 base = mix(vec3(0.090, 0.092, 0.098), vec3(0.200, 0.198, 0.196), tone);
	if (kind > 0.44) { base = mix(vec3(0.115, 0.082, 0.062), vec3(0.205, 0.160, 0.125), tone); }
	if (kind > 0.80) { base = mix(vec3(0.150, 0.066, 0.046), vec3(0.090, 0.112, 0.090), step(0.5, tone)); }
	vec2 course = p / vec2(0.34, 0.24);
	course.x += 0.5 * mod(floor(course.y), 2.0);
	float close = 1.0 - smoothstep(0.05, 0.32, pixel);
	float lip = smoothstep(0.34, 0.5, abs(fract(course.y) - 0.5));
	base *= 1.0 + close * (0.40 * (cell(floor(course) + seed * 63.0) - 0.5) - 0.26 * lip);
	return base * (1.0 + 0.34 * mottling(p / 2.9 + seed * 35.0));
}

// Tar and gravel, silver coating, white membrane, and a few planted decks.
vec3 flat_roof(vec2 p, float seed, float pixel, out float shine) {
	float kind = fract(seed * 61.0);
	float tone = fract(seed * 397.0);
	vec3 base = mix(vec3(0.082, 0.080, 0.078), vec3(0.145, 0.138, 0.128), tone);
	shine = 0.0;
	if (kind > 0.38) { base = mix(vec3(0.265, 0.270, 0.275), vec3(0.37, 0.375, 0.375), tone); shine = 0.25; }
	if (kind > 0.62) { base = mix(vec3(0.225, 0.200, 0.165), vec3(0.30, 0.275, 0.235), tone); shine = 0.0; }
	if (kind > 0.86) { base = mix(vec3(0.46, 0.455, 0.44), vec3(0.56, 0.555, 0.54), tone); }
	vec2 sheet = p / vec2(1.05, 11.0) + seed;
	float close = 1.0 - smoothstep(0.08, 0.6, pixel);
	float seam = smoothstep(0.44, 0.5, abs(fract(sheet.x) - 0.5));
	base *= 1.0 + close * (0.16 * (cell(floor(sheet)) - 0.5) - 0.22 * seam);
	// Ponding, patched tar and foot-worn walkways.
	float pond = smoothstep(0.10, 0.34, mottling(p / 6.3 + seed * 17.0));
	float patchy = step(0.80, cell(floor(p / vec2(3.7, 2.6) + seed * 9.0)));
	base *= 1.0 + 0.30 * mottling(p / 2.1 + seed * 53.0) - 0.30 * pond;
	base = mix(base, vec3(0.062), 0.55 * patchy * (1.0 - smoothstep(0.5, 2.5, pixel)));
	// Skylights with a raised curb.
	vec2 grid = p / vec2(9.0, 7.0) + seed * 7.0;
	vec2 at = (fract(grid) - 0.5) * vec2(9.0, 7.0);
	float light = step(0.70, cell(floor(grid) + seed * 21.0)) * (1.0 - smoothstep(0.35, 1.8, pixel));
	base *= 1.0 - 0.45 * light * box(at + vec2(0.22, 0.28), vec2(0.95, 1.35), vec2(0.15 + pixel));
	base = mix(base, vec3(0.42), light * box(at, vec2(0.88, 1.28), vec2(0.03 + 0.5 * pixel)));
	return mix(base, vec3(0.055, 0.075, 0.092), light * box(at, vec2(0.70, 1.10), vec2(0.03 + 0.5 * pixel)));
}

void street(vec2 uv, float pixel, vec3 view_position, vec3 normal, vec3 eye, out vec3 albedo, out float rough, out vec3 glow) {
	float wear = mottling(uv / 4.0) * (1.0 - smoothstep(1.5, 6.0, pixel));
	float patchy = step(0.86, cell(floor(uv / vec2(2.4, 7.0)))) * (1.0 - smoothstep(0.4, 2.0, pixel));
	albedo = vec3(0.112, 0.113, 0.117) * (1.0 + 0.30 * wear - 0.24 * patchy);
	glow = vec3(0.0);
	float visibility = 1.0 - smoothstep(0.18, 1.5, pixel);
	float x = abs(uv.x);
	float walk = radius >= 2.4 ? smoothstep(0.0, 0.10 + pixel, x - (radius - 1.0)) : 0.0;
	float flag = step(0.95, fract(uv.y / 1.5)) * (1.0 - smoothstep(0.05, 0.25, pixel));
	albedo = mix(albedo, vec3(0.265, 0.260, 0.248) * (1.0 + 0.3 * wear - 0.25 * flag), walk * (1.0 - smoothstep(1.2, 4.0, pixel)));
	if (radius >= 3.0) {
		float lane = radius >= 4.5 ? 1.0 - smoothstep(0.05, 0.16, abs(abs(uv.x) - 1.7)) : 1.0 - smoothstep(0.05, 0.13, x);
		lane *= step(mod(uv.y, 9.0), 3.0);
		float yellow = radius >= 6.0 ? 1.0 - smoothstep(0.04, 0.12, abs(x - 0.16)) : 0.0;
		// Ladder crossings and a stop line at every short block.
		float along = mod(uv.y + 31.0, 80.0);
		float ladder = step(along, 3.4) * step(0.52, fract(uv.x / 1.1)) * (1.0 - walk);
		ladder = max(ladder, step(abs(along - 5.3), 0.28) * (1.0 - walk));
		lane *= step(6.0, along);
		albedo = mix(albedo, vec3(0.60), max(lane, ladder) * visibility * 0.8);
		albedo = mix(albedo, vec3(0.55, 0.36, 0.045), yellow * visibility * 0.85);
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
		vec3 tint = mix(BAY_AMBER, vec3(1.0, 0.74, 0.46), nearby);
		glow = night * tint * (0.36 * (0.055 + pool) + pool * glint);
	}
}

// Black iron stairs zigzagging down the front, a balcony at every floor.
float escape(vec2 uv, float seed, float storey, float height, vec2 footprint) {
	float bay = 8.2;
	float x = (fract(uv.x / bay + 0.5) - 0.5) * bay;
	float level = uv.y / storey;
	if (level < 1.0 || uv.y > height - 1.2) { return 0.0; }
	float rise = fract(level) * storey;
	float turn = mod(floor(level), 2.0) < 0.5 ? 1.0 : -1.0;
	float inside = step(abs(x), 1.75);
	vec2 feather = 0.02 + 0.6 * footprint;
	float floor_line = line(rise - 0.05, 0.05, feather.y);
	float rail = line(rise - 1.0, 0.03, feather.y);
	float bars = mix(0.34, step(0.72, fract(x / 0.2)), 1.0 - smoothstep(0.02, 0.09, footprint.x)) * step(rise, 1.0);
	float stair = line(x * turn - mix(-1.35, 1.35, rise / storey), 0.10, feather.x + feather.y);
	return inside * max(max(floor_line, rail), max(0.62 * bars, stair));
}

void fragment() {
	float seed = abs(building.x);
	vec2 footprint = fwidth(UV);
	float pixel = max(footprint.x, footprint.y);
	int kind = int(round(wall.a * 7.0));
	ROUGHNESS = 0.89;

	if (seed == 0.0) {
		street(UV, pixel, VERTEX, NORMAL, VIEW, ALBEDO, ROUGHNESS, EMISSION);
	} else if (facing.y > 0.2) {
		vec3 sky_view = photo(world.xz, clamp(log2(max(pixel, 0.01) / 1.6), 0.0, 6.0));
		float bright = dot(sky_view, vec3(0.3, 0.59, 0.11));
		vec3 finish;
		if (kind == HOUSE) {
			finish = shingles(UV, seed, pixel);
		} else {
			float shine;
			finish = flat_roof(UV, seed, pixel, shine);
			METALLIC = shine;
			ROUGHNESS = 0.89 - shine;
		}
		// The survey photograph supplies each roof's own tone.
		vec3 hue = clamp(sky_view / max(bright, 0.02), vec3(0.74), vec3(1.35));
		finish *= mix(vec3(1.0), hue, 0.55) * mix(1.0, clamp(0.45 + 1.7 * bright, 0.5, 1.6), 0.6);
		ALBEDO = finish;
	} else if (!FRONT_FACING || kind == BLIND) {
		// Lot-line walls and the backs of parapets: common brick, tar and paint.
		vec3 paint = mix(wall.rgb * 0.82, vec3(0.235, 0.130, 0.092), kind == BLIND ? 0.42 : 0.0);
		float stain = smoothstep(-0.05, 0.4, mottling(vec2(UV.x / 1.9, UV.y / 9.0) + seed * 71.0));
		paint *= 1.0 + 0.30 * mottling(UV / 3.4 + seed * 13.0) - 0.20 * stain;
		// Painted advertising long since faded, on one wall in nine.
		float sign_wall = step(0.89, fract(seed * 577.0)) * box(UV - vec2(6.5, building.y * 0.62), vec2(4.5, building.y * 0.2), vec2(0.1 + pixel));
		paint = mix(paint, mix(vec3(0.42, 0.39, 0.33), vec3(0.12, 0.16, 0.24), step(0.5, fract(seed * 91.0))), 0.45 * sign_wall);
		paint = brickwork(paint, UV, seed, pixel);
		ALBEDO = paint * (0.62 + 0.38 * smoothstep(0.0, building.y * 0.8, UV.y));
		EMISSION = paint * vec3(1.0, 0.62, 0.30) * night * 0.16 * exp(-max(UV.y, 0.0) / 6.0);
	} else {
		float height = max(building.y, 1.0); // Slivers would divide by zero.
		float grounded = step(0.0, building.x);
		float grand = smoothstep(42.0, 60.0, height);
		float variety = fract(seed * 263.0);
		float storey = 3.1;
		float bay = 2.6;
		switch (kind) {
			case HOUSE: storey = 2.9; bay = 3.1; break;
			case ROW: storey = 3.35; bay = 1.95; break;
			case BRICK: storey = 3.05; bay = 2.2 + 0.7 * variety; break;
			case MASONRY: storey = 3.6; bay = 2.3 + 0.5 * variety; break;
			case GLASS: storey = 3.95; bay = 1.5; break;
			case SLAB: storey = 2.85; bay = 3.3 + 0.6 * variety; break;
			case LOFT: storey = 4.1; bay = 2.7 + 0.5 * variety; break;
		}
		float floors = max(1.0, round(height / storey));
		vec2 pitch = vec2(bay, height / floors);
		vec2 cells = UV / pitch;
		float level = floor(cells.y);
		vec2 at = (fract(cells) - vec2(0.5)) * pitch;
		vec2 keep = 1.0 - smoothstep(vec2(0.22), vec2(0.85), footprint / pitch);
		float detail = min(keep.x, keep.y);
		vec2 feather = vec2(0.03) + 0.55 * footprint;
		float side = dot(facing.xz, vec2(17.0, 29.0));
		float room = cell(vec2(floor(cells.x), level) + seed * 93.0 + side);
		float near = 1.0 - smoothstep(0.10, 0.55, pixel);
		vec3 paint = wall.rgb * (1.0 + 0.18 * mottling(vec2(UV.x / 5.0, UV.y / 11.0) + seed * 35.0));
		vec3 stone = mix(wall.rgb, vec3(0.47, 0.42, 0.33), 0.62);
		vec3 finish = paint;
		vec3 glass = vec3(0.022, 0.029, 0.036) * (0.6 + 0.9 * room);
		float drop = height - UV.y;
		float windows = 0.0;
		float cover = 0.3;
		float office = 0.0;
		float shop = 0.0;
		float mirror = 0.10;

		if (kind == GLASS) {
			// Panes between mullions, with a spandrel at each floor slab.
			float style = fract(seed * 877.0);
			office = step(0.30, fract(seed * 151.0));
			float slab = style < 0.55 ? 0.20 : (style < 0.8 ? 0.36 : 0.09);
			vec2 half_size = vec2(0.5 * pitch.x - (style > 0.8 ? 0.16 : 0.05), pitch.y * (0.5 - 0.5 * slab));
			vec2 pane = box(at + vec2(0.0, pitch.y * 0.5 * slab), half_size, feather) * vec2(1.0);
			cover = 1.0 - slab;
			windows = mix(cover, pane.x, detail);
			vec3 spandrel = mix(wall.rgb * 1.9 + 0.015, wall.rgb * 0.7, step(0.5, fract(seed * 31.0)));
			vec3 frame = style > 0.8 ? vec3(0.46, 0.46, 0.45) : spandrel;
			finish = mix(spandrel, frame, smoothstep(half_size.x - 0.02, half_size.x + 0.02, abs(at.x)) * keep.x);
			// Louvred machine floors break the tall shafts.
			float plant = step(60.0, height) * step(abs(mod(level + floor(seed * 13.0), 27.0) - 13.0), 0.6);
			plant = max(plant, step(90.0, height) * step(drop, 4.0));
			finish = mix(finish, wall.rgb * 1.1 + 0.02, plant);
			windows *= 1.0 - 0.8 * plant;
			glass = wall.rgb * (0.55 + 0.5 * room);
			mirror = 0.42;
			ROUGHNESS = 0.4;
			METALLIC = 0.35;
		} else if (kind == MASONRY) {
			office = step(0.42, fract(seed * 151.0)) * grand;
			float deco = grand * step(0.35, fract(seed * 877.0));
			float tall = 0.31 * pitch.y;
			vec2 spot = at + vec2(0.0, 0.1);
			vec2 half_size = vec2(0.46 + 0.10 * deco, tall);
			windows = box(spot, half_size, feather);
			cover = 4.0 * half_size.x * tall / (pitch.x * pitch.y);
			// Sunk window bays between full-height piers, bronze or brick spandrels.
			float channel = box(vec2(spot.x, 0.0), vec2(half_size.x + 0.10, 1.0), feather) * deco;
			vec3 spandrel = mix(paint * 0.62, vec3(0.085, 0.072, 0.056), step(0.55, fract(seed * 1451.0)));
			finish = mix(finish, spandrel, channel * mix(0.42, 1.0, keep.x) * keep.x);
			finish *= 1.0 - 0.14 * deco * (1.0 - keep.x);
			float frame = box(spot, half_size + vec2(0.14, 0.17), feather) - windows;
			finish *= 1.0 + 0.16 * frame * detail * (1.0 - deco);
			finish *= 1.0 - 0.22 * line(abs(at.y) - 0.5 * pitch.y, 0.09, footprint.y) * keep.y * (1.0 - deco);
			// A limestone base, and ornament under each parapet.
			float base = 1.0 - smoothstep(-footprint.y, footprint.y, UV.y - min(9.5, height * 0.3));
			finish = mix(finish, stone * 1.06, base * 0.75 * grounded);
			float crown = 1.0 - smoothstep(-footprint.y, footprint.y, drop - (1.6 + 1.6 * grand));
			float dentil = mix(0.5, step(0.5, fract(UV.x / 1.1)), 1.0 - smoothstep(0.1, 0.5, footprint.x));
			finish = mix(finish, stone * (0.86 + 0.34 * dentil), crown);
			windows *= 1.0 - crown;
			finish *= 1.0 - 0.38 * line(drop - 2.0 - 1.6 * grand, 0.32, 0.2 + footprint.y);
			shop = (1.0 - step(1.0, level)) * grounded;
		} else if (kind == BRICK) {
			vec2 spot = at + vec2(0.0, 0.08);
			vec2 half_size = vec2(0.44 + 0.12 * step(0.7, variety), 0.80);
			windows = box(spot, half_size, feather);
			cover = 4.0 * half_size.x * half_size.y / (pitch.x * pitch.y);
			finish = brickwork(finish, UV, seed, pixel);
			float lintel = box(spot - vec2(0.0, half_size.y + 0.13), vec2(half_size.x + 0.14, 0.13), feather);
			float sill = box(spot + vec2(0.0, half_size.y + 0.08), vec2(half_size.x + 0.10, 0.08), feather);
			finish = mix(finish, stone, max(lintel, sill) * detail * step(0.25, fract(seed * 733.0)));
			float unit = box(spot + vec2(0.0, half_size.y - 0.22), vec2(0.33, 0.22), feather) * step(0.72, fract(room * 17.0));
			windows *= 1.0 - unit * detail;
			finish = mix(finish, vec3(0.42, 0.42, 0.40), unit * detail);
			// Belt courses and a bracketed sheet-metal cornice.
			float belt = line(UV.y - pitch.y * (1.0 + 2.0 * step(18.0, height)), 0.16, footprint.y) * keep.y;
			finish = mix(finish, stone, belt * 0.8);
			const vec3 METAL[4] = { vec3(0.055, 0.075, 0.062), vec3(0.17, 0.085, 0.060), vec3(0.36, 0.33, 0.27), vec3(0.060, 0.060, 0.064) };
			float cap = 1.0 - smoothstep(0.80, 0.86 + footprint.y, drop);
			float bracket = mix(0.6, step(0.42, fract(UV.x / 0.8)), 1.0 - smoothstep(0.08, 0.4, footprint.x));
			finish = mix(finish, METAL[int(fract(seed * 1973.0) * 3.99)] * (0.65 + 0.55 * bracket), cap);
			finish *= 1.0 - 0.45 * smoothstep(0.80, 0.95, drop) * (1.0 - smoothstep(1.1, 1.9, drop));
			windows *= 1.0 - cap;
			shop = (1.0 - step(1.0, level)) * step(0.42, fract(seed * 2203.0)) * step(11.0, height) * grounded;
			if (grounded > 0.0 && height < 26.0 && height > 11.0 && fract(seed * 419.0) < 0.52) {
				float iron = escape(UV, seed, pitch.y, height, footprint) * keep.y;
				finish = mix(finish, vec3(0.018), 0.85 * iron);
				glass = mix(glass, vec3(0.018), 0.85 * iron);
			}
		} else if (kind == ROW) {
			vec2 spot = at + vec2(0.0, 0.05);
			float parlour = level == 1.0 ? 1.22 : 0.98;
			vec2 half_size = vec2(0.47, parlour);
			windows = box(spot, half_size, feather);
			cover = 0.29;
			float frame = box(spot, half_size + vec2(0.17, 0.22), feather) - windows;
			finish *= 1.0 + 0.24 * frame * detail;
			float hood = box(spot - vec2(0.0, parlour + 0.22), vec2(0.72, 0.13), feather);
			finish = mix(finish, wall.rgb * 1.30, hood * detail);
			finish *= 1.0 - 0.42 * box(spot - vec2(0.0, parlour - 0.09), vec2(0.47, 0.13), feather) * detail;
			// Rusticated basement, stoop shadows and a painted door.
			float base = 1.0 - step(1.0, cells.y);
			float joint = smoothstep(0.42, 0.5, abs(fract(UV.y / 0.45) - 0.5));
			finish *= 1.0 - base * (0.08 + 0.22 * joint * near);
			float cap = 1.0 - smoothstep(0.92, 0.98 + footprint.y, drop);
			float bracket = mix(0.6, step(0.40, fract(UV.x / 0.98)), 1.0 - smoothstep(0.08, 0.4, footprint.x));
			vec3 metal = mix(vec3(0.052, 0.048, 0.046), wall.rgb * 0.62, step(0.5, fract(seed * 1973.0)));
			finish = mix(finish, metal * (0.7 + 0.6 * bracket), cap);
			finish *= 1.0 - 0.45 * smoothstep(0.92, 1.05, drop) * (1.0 - smoothstep(1.2, 2.0, drop));
			windows *= 1.0 - cap;
		} else if (kind == SLAB) {
			// Post-war housing: brick or white glazed brick, some with balconies.
			float balcony = step(0.62, variety) * step(26.0, height);
			vec2 half_size = vec2(pitch.x * (0.24 + 0.16 * step(0.4, fract(seed * 97.0))), 0.68);
			windows = box(at + vec2(0.0, -0.08), half_size, feather);
			cover = 4.0 * half_size.x * half_size.y / (pitch.x * pitch.y);
			finish = brickwork(finish, UV, seed, pixel);
			float sash = 1.0 - smoothstep(0.03, 0.06 + 0.4 * pixel, abs(abs(at.x) - half_size.x * 0.34));
			glass = mix(glass, vec3(0.36), sash * near);
			float unit = box(vec2(abs(at.x) - half_size.x * 0.66, at.y + 0.46), vec2(0.34, 0.2), feather) * step(0.55, fract(room * 17.0));
			finish = mix(finish, vec3(0.44, 0.44, 0.42), unit * detail);
			windows *= 1.0 - unit * detail;
			float column = step(0.55, fract(cells.x * 0.5 + seed));
			float parapet = balcony * column * box(at + vec2(0.0, pitch.y * 0.5 - 0.55), vec2(pitch.x * 0.5, 0.55), feather) * step(1.0, cells.y);
			finish = mix(finish, mix(vec3(0.46, 0.45, 0.42), wall.rgb * 1.2, 0.5), parapet * keep.y);
			windows *= 1.0 - parapet * keep.y;
			finish *= 1.0 - 0.30 * balcony * column * smoothstep(0.30, 0.47, at.y / pitch.y) * keep.y;
			finish = mix(finish, vec3(0.45, 0.44, 0.41), 0.6 * line(drop, 0.35, footprint.y));
		} else if (kind == LOFT) {
			// Cast-iron columns around wide sashes, or steel windows in brick.
			float iron = step(0.17, wall.g) * step(9.0, height);
			vec2 half_size = vec2(pitch.x * mix(0.34, 0.41, iron), pitch.y * mix(0.29, 0.36, iron));
			if (height < 9.0) { half_size *= vec2(0.75, 0.62); }
			windows = box(at + vec2(0.0, 0.05), half_size, feather);
			cover = 4.0 * half_size.x * half_size.y / (pitch.x * pitch.y);
			if (iron < 0.5) { finish = brickwork(finish, UV, seed, pixel); }
			vec2 bars = abs(fract(at / vec2(0.62, 0.78) + 0.5) - 0.5);
			float mullion = smoothstep(0.44, 0.47, max(bars.x, bars.y)) * (1.0 - smoothstep(0.03, 0.14, pixel));
			glass = mix(glass, mix(vec3(0.05), wall.rgb * 0.9, iron), mullion);
			float ledge = line(abs(at.y) - 0.5 * pitch.y, 0.17, footprint.y) * keep.y;
			finish *= 1.0 + 0.22 * iron * ledge;
			finish *= 1.0 - 0.30 * iron * smoothstep(0.36, 0.42, at.y / pitch.y) * (1.0 - ledge) * keep.y;
			float cap = 1.0 - smoothstep(1.0, 1.06 + footprint.y, drop);
			float bracket = mix(0.6, step(0.45, fract(UV.x / 1.3)), 1.0 - smoothstep(0.08, 0.5, footprint.x));
			finish = mix(finish, wall.rgb * (0.72 + 0.5 * bracket), cap * step(9.0, height));
			finish *= 1.0 - 0.42 * step(9.0, height) * smoothstep(1.0, 1.15, drop) * (1.0 - smoothstep(1.3, 2.3, drop));
			windows *= 1.0 - cap;
			shop = (1.0 - step(1.0, level)) * step(9.0, height) * grounded;
		} else {
			// Clapboard, stucco and brick veneer.
			vec2 half_size = vec2(0.50, 0.66);
			windows = box(at, half_size, feather) * step(0.22, cell(vec2(floor(cells.x), seed * 57.0) + side));
			cover = 0.13;
			float frame = box(at, half_size + 0.12, feather) - windows;
			float board = smoothstep(0.40, 0.5, abs(fract(UV.y / 0.17) - 0.5)) * (1.0 - smoothstep(0.03, 0.12, pixel));
			finish *= 1.0 - 0.24 * board;
			finish = mix(finish, vec3(0.58), max(frame, 0.0) * detail * step(0.3, variety));
		}

		vec3 trade = vec3(0.0);
		if (shop > 0.0) {
			// Shopfronts, lobbies, awnings and signs along the pavement.
			float front_width = 6.2;
			float unit = floor(UV.x / front_width);
			float pick = cell(vec2(unit, seed * 57.0));
			vec2 spot = vec2((fract(UV.x / front_width) - 0.5) * front_width, UV.y);
			float window_band = box(spot - vec2(0.0, 1.45), vec2(2.75, 1.15), feather);
			float board = box(spot - vec2(0.0, 3.0), vec2(2.9, 0.36), feather) * step(0.24, pick);
			const vec3 SIGNS[8] = { vec3(0.42, 0.035, 0.030), vec3(0.030, 0.12, 0.070), vec3(0.035, 0.075, 0.24), vec3(0.50, 0.30, 0.035),
					vec3(0.045), vec3(0.48, 0.46, 0.42), vec3(0.26, 0.055, 0.14), vec3(0.050, 0.18, 0.21) };
			trade = SIGNS[int(fract(pick * 31.0) * 7.99)];
			float strength = mix(0.45, 1.0, keep.x);
			finish = mix(mix(finish, stone * 0.8, 0.5), trade, board * strength * step(UV.y, 3.6));
			windows = mix(0.42, window_band, keep.x) * step(0.0, UV.y) * (1.0 - board);
			cover = 0.42;
			room = 0.4 + 0.6 * pick;
			trade *= board;
		} else if (kind != GLASS) {
			windows = mix(cover, windows, detail) * step(0.0, UV.y) * step(2.4, height);
			if (kind != HOUSE) { windows *= smoothstep(0.7, 1.0, drop); }
		}

		// Pale coping along every parapet.
		if (kind != HOUSE) { finish = mix(finish, vec3(0.40, 0.385, 0.35), 0.7 * line(drop, 0.16, footprint.y)); }

		float facing_ratio = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
		float fresnel = mirror + (1.0 - mirror) * pow(1.0 - facing_ratio, 4.0);
		vec3 ray = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, NORMAL), 0.0)).xyz;
		// Panes never hang perfectly true, so reflections break up between them.
		ray += (vec3(cell(vec2(room, 1.7)), cell(vec2(room, 5.1)), cell(vec2(room, 9.3))) - 0.5) * 0.05 * detail;
		vec3 mirror_light = mirrored(normalize(ray), world) * fresnel * windows * (1.0 - night);
		if (kind == GLASS) { mirror_light *= mix(vec3(1.0), wall.rgb * 6.0 + 0.45, 0.45); }

		ALBEDO = mix(finish, glass, windows);
		// Narrow streets keep the lower floors in shade.
		float shade = 0.56 + 0.44 * max(1.0 - grounded, smoothstep(0.0, min(height * 0.8, 34.0), UV.y));
		ALBEDO *= shade;
		ROUGHNESS = mix(ROUGHNESS, kind == GLASS ? 0.08 : 0.18, windows);
		METALLIC = mix(METALLIC, kind == GLASS ? 0.25 : 0.05, windows);

		float late = hour < 6.0 ? 1.0 : smoothstep(20.0, 24.0, hour);
		float occupied = mix(0.46 - 0.24 * late, 0.52 - 0.34 * late, office);
		// Offices light whole floors at a time.
		float story = cell(vec2(seed * 43.0, level));
		occupied *= mix(1.0, 0.25 + 1.5 * story, office);
		float lit = smoothstep(0.97 - occupied, 1.03 - occupied, room);
		vec3 light = mix(vec3(1.32, 0.70, 0.29), vec3(1.10, 0.86, 0.58), step(0.62, fract(room * 13.0)));
		light = mix(light, mix(vec3(1.0, 0.93, 0.78), vec3(0.80, 0.93, 1.0), step(0.6, fract(seed * 71.0))), office);
		light *= 0.55 + 0.9 * fract(room * 41.0);
		float average = occupied * mix(0.36, 0.52, office);
		if (shop > 0.0) {
			lit = 0.9;
			average = 0.85;
			light = mix(vec3(1.60, 1.02, 0.52), vec3(1.25, 1.22, 1.10), step(0.5, fract(room * 7.0)));
		}
		EMISSION = light * mix(average, lit, detail) * windows * night * (0.34 + 0.16 * office);
		EMISSION += trade * night * 1.9;
		// Street lamps wash the lower storeys; a few crowns are floodlit.
		EMISSION += finish * vec3(1.0, 0.64, 0.32) * night * 0.46 * grounded * exp(-max(UV.y, 0.0) / 6.5);
		float beacon = step(120.0, height + world.y * 0.25) * step(0.55, fract(seed * 3301.0)) * step(35.0, height);
		vec3 flood = mix(vec3(1.0, 0.80, 0.52), vec3(0.72, 0.84, 1.0), step(0.7, fract(seed * 5501.0)));
		EMISSION += (finish + 0.04) * flood * night * beacon * 1.15 * exp(-max(drop, 0.0) / 9.0) * (kind == GLASS ? 0.35 : 1.0);
		EMISSION += mirror_light * shade;
	}
	if (seed != 0.0) {
		ALBEDO *= 1.0 - 0.18 * wetness;
		haze_land(length(world.xz - CAMERA_POSITION_WORLD.xz), ALBEDO, EMISSION, SPECULAR);
	}
}
