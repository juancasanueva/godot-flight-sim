shader_type spatial;
render_mode cull_disabled;

#include "res://scenery/world/streetlight.gdshaderinc"
#include "res://sky/horizon.gdshaderinc"

uniform float night = 0.0;
uniform float hour = 12.0;
uniform float wetness = 0.0;
uniform bool avenues = false;
uniform bool paris = false;
uniform bool cape = false;
uniform bool rio = false;
// Painted terraces of the Bo-Kaap: centre east, centre south, radius.
uniform vec3 painted = vec3(0.0, 0.0, 1.0);

// UV is in local metres. UV2 is constant across the whole footprint:
// signed finish (pitched / flat or zero for streets), then exposed height.
varying flat vec2 building;
varying flat float horizontal;
varying flat float side;
varying flat float radius;
varying flat float terrace;

void vertex() {
	if (avenues && UV2.x != 0.0) {
		// Long Paris tower walls can cross a dip up to 5.12 m below the
		// sampled corners. Extend only the buried edge, not raised parts
		// (UV.y == 0). Move the texture origin with it to keep floors fixed.
		if (paris && UV2.y >= 40.0 && NORMAL.y < 0.5 && UV.y < 0.0) {
			VERTEX.y -= 6.0;
			UV.y -= 6.0;
		}
		// NYC building parts can share a face but have different finishes.
		// Give each footprint a stable depth priority along the eye ray.
		// The batches are unscaled; moving along the ray keeps edges aligned.
		vec3 eye = transpose(mat3(MODELVIEW_MATRIX)) * (-MODELVIEW_MATRIX[3].xyz);
		VERTEX += (eye - VERTEX) * (0.00005 * abs(UV2.x));
	}
	building = UV2;
	horizontal = NORMAL.y;
	terrace = 0.0;
	if (cape && UV2.x != 0.0) {
		vec2 place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz - painted.xy;
		terrace = 1.0 - smoothstep(0.75, 1.0, length(place) / painted.z);
	}
	side = dot(NORMAL.xz, vec2(17.0, 29.0));
	// Drape cuts can introduce interior vertices, not just the two shoulders.
	radius = UV2.x == 0.0 && UV2.y > 0.0 ? UV2.y : abs(UV.x);
}

float sample_cell(vec2 p) {
	vec3 q = fract(p.xyx * vec3(0.1031, 0.1030, 0.0973));
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

// Broad, weathered patches underneath the smaller manufactured patterns.
float mottling(vec2 p) {
	vec2 cell = floor(p);
	vec2 blend = smoothstep(vec2(0.0), vec2(1.0), fract(p));
	float a = mix(sample_cell(cell), sample_cell(cell + vec2(1.0, 0.0)), blend.x);
	float b = mix(sample_cell(cell + vec2(0.0, 1.0)), sample_cell(cell + 1.0), blend.x);
	return mix(a, b, blend.y) - 0.5;
}

vec3 shingles(vec2 p, float seed, float pixel) {
	float clay = step(0.72, seed);
	vec3 slate = mix(vec3(0.084, 0.09, 0.10), vec3(0.24, 0.19, 0.15), seed * 1.35);
	vec3 roof = mix(slate, vec3(0.37, 0.12, 0.058), clay);
	vec2 courses = p / mix(vec2(0.78, 0.26), vec2(0.27, 0.36), clay);
	courses.x += 0.5 * mod(floor(courses.y), 2.0) * (1.0 - clay);
	vec2 seam = abs(fract(courses) - 0.5);
	float lip = smoothstep(0.36, 0.5, seam.y);
	float tile = sample_cell(floor(courses) + seed * 63.0) - 0.5;
	float roll = cos(courses.x * 6.283) * clay;
	float close = 1.0 - smoothstep(0.055, 0.31, pixel);
	roof *= 1.0 + close * (0.32 * tile - 0.32 * lip + 0.19 * roll);
	float ridge = 1.0 - smoothstep(0.08, 0.18 + pixel, abs(p.y));
	return roof * (1.0 + 0.31 * ridge * (1.0 - smoothstep(0.2, 1.1, pixel)));
}

vec3 flat_roof(vec2 p, float seed, float pixel) {
	// Tar, silver sheeting and light membrane roofs have different widths.
	float metal = step(0.36, seed) - step(0.64, seed);
	vec3 base = mix(vec3(0.14, 0.132, 0.12), vec3(0.53, 0.52, 0.47), seed);
	base = mix(base, vec3(0.29, 0.32, 0.34), metal);
	vec2 sheets = p / mix(vec2(4.0, 8.0), vec2(1.2, 12.0), metal) + seed;
	vec2 seam = abs(fract(sheets) - 0.5);
	float joint = smoothstep(0.455, 0.5, max(seam.x, seam.y));
	float panel = sample_cell(floor(sheets)) - 0.5;
	float detail = 1.0 - smoothstep(0.18, 1.3, pixel * (1.0 + metal));
	base *= 1.0 + detail * (0.16 * panel - 0.28 * joint);

	// Intermittent skylights, with a raised curb and a short contact shadow.
	vec2 grid = p / vec2(12.0, 9.0) + seed;
	float clear = 1.0 - smoothstep(0.35, 2.0, pixel);
	float rooflight = step(0.48, sample_cell(floor(grid) + seed * 21.0)) * clear;
	vec2 box = (fract(grid) - 0.5) * vec2(6.0, 9.0);
	vec2 offset = abs(box + vec2(0.13, 0.3));
	float shadow = 1.0 - smoothstep(1.0, 1.3 + pixel, max(offset.x, offset.y));
	base *= 1.0 - 0.57 * rooflight * shadow;
	float rim = max(abs(box.x), abs(box.y));
	float opening = 1.0 - smoothstep(0.92, 1.08 + pixel, rim);
	float curb = smoothstep(0.75, 0.92, rim);
	vec3 glass = mix(vec3(0.073, 0.114, 0.145), vec3(0.59, 0.57, 0.52), curb);
	return mix(base, glass, opening * rooflight);
}

// Clay tile, brown concrete tile, corrugated iron and weathered asbestos.
vec3 cape_roof(vec2 p, float seed, float pixel) {
	float kind = fract(seed * 61.0);
	float tone = fract(seed * 397.0);
	vec3 base = mix(vec3(0.235, 0.085, 0.048), vec3(0.30, 0.135, 0.078), tone);
	float iron = 0.0;
	if (kind > 0.42) { base = mix(vec3(0.115, 0.082, 0.066), vec3(0.185, 0.15, 0.125), tone); }
	if (kind > 0.60) {
		base = mix(vec3(0.17, 0.175, 0.18), vec3(0.31, 0.31, 0.30), tone);
		base = mix(base, vec3(0.21, 0.115, 0.07), smoothstep(0.05, 0.3, mottling(p / 2.7 + seed * 91.0)) * 0.6);
		iron = 1.0;
	}
	if (kind > 0.92) { base = mix(vec3(0.07, 0.13, 0.095), vec3(0.09, 0.12, 0.17), step(0.5, tone)); }
	vec2 courses = p / mix(vec2(0.30, 0.37), vec2(0.42, 3.0), iron);
	float close = 1.0 - smoothstep(0.06, 0.34, pixel);
	float lip = smoothstep(0.38, 0.5, abs(fract(courses.y) - 0.5));
	float tile = sample_cell(floor(courses) + seed * 63.0) - 0.5;
	base *= 1.0 + close * (0.17 * cos(courses.x * 6.283) - 0.24 * lip + 0.2 * tile * (1.0 - iron));
	float ridge = 1.0 - smoothstep(0.08, 0.18 + pixel, abs(p.y));
	return base * (1.0 + 0.25 * ridge * (1.0 - smoothstep(0.2, 1.1, pixel)));
}

// Limewash, plaster and facebrick; bright colours on the Bo-Kaap terraces.
vec3 cape_wall(float seed, float height, float bright) {
	float kind = fract(seed * 61.0 + 0.37);
	float tone = fract(seed * 397.0);
	vec3 wall = mix(vec3(0.40, 0.385, 0.35), vec3(0.47, 0.455, 0.42), tone);
	if (kind > 0.38) { wall = mix(vec3(0.42, 0.345, 0.235), vec3(0.37, 0.30, 0.225), tone); }
	if (kind > 0.62) { wall = mix(vec3(0.225, 0.115, 0.078), vec3(0.275, 0.165, 0.11), tone); }
	if (kind > 0.80) { wall = mix(vec3(0.27, 0.275, 0.27), vec3(0.36, 0.35, 0.33), tone); }
	if (kind > 0.93) { wall = mix(vec3(0.23, 0.32, 0.36), vec3(0.42, 0.27, 0.21), step(0.5, tone)); }
	if (height < 15.0 && fract(seed * 151.0) < bright) {
		const vec3 PAINTS[8] = {
			vec3(0.52, 0.13, 0.25), vec3(0.56, 0.38, 0.055), vec3(0.11, 0.36, 0.40), vec3(0.50, 0.17, 0.05),
			vec3(0.26, 0.41, 0.09), vec3(0.09, 0.20, 0.42), vec3(0.54, 0.30, 0.32), vec3(0.42, 0.075, 0.055)
		};
		wall = PAINTS[int(fract(seed * 733.0) * 7.99)];
	}
	return wall;
}

// Clay tile, fibre cement and bare slabs. Blue tanks stand on the terraces.
vec3 rio_roof(vec2 p, float seed, float pixel, bool informal, out float slope) {
	float kind = fract(seed * 61.0);
	float tone = fract(seed * 397.0);
	float clay = step(kind, informal ? 0.10 : 0.56);
	float sheet = step(kind, informal ? 0.46 : 0.82) * (1.0 - clay);
	float age = mottling(p / 2.3 + seed * 91.0);
	vec3 slab = mix(vec3(0.235, 0.22, 0.20), vec3(0.37, 0.355, 0.33), tone) * (1.0 + 0.5 * age);
	vec3 base = mix(slab, mix(vec3(0.33, 0.125, 0.062), vec3(0.42, 0.19, 0.10), tone), clay);
	vec3 cement = mix(vec3(0.205, 0.20, 0.19), vec3(0.37, 0.365, 0.35), tone);
	cement = mix(cement, vec3(0.24, 0.115, 0.06), smoothstep(0.12, 0.4, age) * step(0.6, tone));
	base = mix(base, cement, sheet);
	vec2 courses = p / mix(vec2(0.24, 0.40), vec2(0.35, 1.8), sheet);
	float close = (1.0 - smoothstep(0.06, 0.34, pixel)) * (clay + sheet);
	float lip = smoothstep(0.38, 0.5, abs(fract(courses.y) - 0.5));
	float tile = sample_cell(floor(courses) + seed * 63.0) - 0.5;
	base *= 1.0 + close * (0.17 * cos(courses.x * 6.283) - 0.24 * lip + 0.22 * tile * clay);
	slope = clay + 0.4 * sheet;
	base *= 1.0 + 0.25 * slope * (1.0 - smoothstep(0.08, 0.18 + pixel, abs(p.y))) * (1.0 - smoothstep(0.2, 1.1, pixel));
	if (informal || clay + sheet < 0.5) {
		vec2 at = p - (vec2(fract(seed * 733.0), fract(seed * 1543.0)) - 0.5) * 2.6;
		float rim = length(at);
		float shadow = 1.0 - smoothstep(0.7, 1.05 + pixel, length(at + vec2(0.3, 0.2)));
		float tank = 1.0 - smoothstep(0.68, 0.76 + pixel * 0.7, rim);
		vec3 blue = mix(vec3(0.015, 0.115, 0.33), vec3(0.04, 0.21, 0.47), smoothstep(0.7, 0.3, rim));
		base = mix(base * (1.0 - 0.5 * shadow), blue, tank * step(0.35, tone) * (1.0 - smoothstep(0.7, 2.2, pixel)));
	}
	return base;
}

// White and cream render in the city; hollow brick and raw cement on the hills.
vec3 rio_wall(float seed, float height, bool informal) {
	float kind = fract(seed * 61.0 + 0.37);
	float tone = fract(seed * 397.0);
	if (informal) {
		if (kind < 0.52) { return mix(vec3(0.30, 0.125, 0.068), vec3(0.37, 0.185, 0.11), tone); }
		if (kind < 0.70) { return mix(vec3(0.25, 0.24, 0.225), vec3(0.35, 0.335, 0.31), tone); }
	} else {
		vec3 white = mix(vec3(0.49, 0.475, 0.44), vec3(0.58, 0.57, 0.54), tone);
		if (kind < 0.40) { return white; }
		if (kind < 0.66) { return mix(vec3(0.52, 0.455, 0.345), vec3(0.45, 0.385, 0.30), tone); }
		if (height > 14.0) {
			if (kind < 0.80) { return mix(vec3(0.37, 0.30, 0.25), vec3(0.30, 0.215, 0.165), tone); }
			if (kind < 0.93) { return mix(vec3(0.31, 0.32, 0.32), vec3(0.42, 0.42, 0.41), tone); }
			return vec3(0.33, 0.40, 0.42);
		}
	}
	const vec3 PAINTS[8] = {
		vec3(0.50, 0.30, 0.11), vec3(0.47, 0.235, 0.175), vec3(0.24, 0.37, 0.40), vec3(0.32, 0.41, 0.25),
		vec3(0.52, 0.40, 0.16), vec3(0.17, 0.29, 0.44), vec3(0.50, 0.335, 0.31), vec3(0.51, 0.50, 0.47)
	};
	return PAINTS[int(fract(seed * 733.0) * 7.99)];
}

// Standing seams run down the zinc sheets. Match the top storey to
// this finish so the dormers sit in a dark band above the stone cornice.
vec3 zinc(vec2 p, float seed, float pixel) {
	vec3 base = mix(vec3(0.095, 0.11, 0.14), vec3(0.31, 0.33, 0.37), seed);
	float seam = smoothstep(0.42, 0.50, abs(fract(p.x / 0.65) - 0.5));
	float ridge = 1.0 - smoothstep(0.1, 0.25 + pixel, abs(p.y));
	return base * (1.0 + 0.26 * seam * (1.0 - smoothstep(0.04, 0.35, pixel)) + 0.18 * ridge);
}

void fragment() {
	bool stone = paris && building.y >= 10.0 && building.y < 34.0;
	float seed = abs(building.x);
	// Houses in the favelas have an odd number of eighths in their height.
	bool informal = rio && abs(fract(building.y * 4.0) - 0.5) < 0.02;
	vec2 footprint = fwidth(UV);
	float pixel = max(footprint.x, footprint.y);
	ROUGHNESS = 0.89;

	if (seed == 0.0) {
		float wear = mottling(UV / 4.0) * (1.0 - smoothstep(1.5, 6.0, pixel));
		ALBEDO = COLOR.rgb * vec3(0.52, 0.54, 0.58) * (1.0 + 0.22 * wear);
		// New York's local road survey uses signed across/along coordinates.
		// Fade markings before they become subpixel on high-altitude passes.
		if (avenues && radius >= 3.0) {
			float x = abs(UV.x);
			float edge = 1.0 - smoothstep(0.06, 0.17, abs(radius - x - 0.45));
			float dash = 1.0 - smoothstep(0.06, 0.17, abs(x - 3.2));
			dash *= step(5.5, radius) * step(mod(UV.y, 9.0), 3.2);
			float center = 1.0 - smoothstep(0.06, 0.16, abs(x - 0.14));
			float visibility = 1.0 - smoothstep(0.18, 1.5, pixel);
			ALBEDO = mix(ALBEDO, (paris ? vec3(0.8) : vec3(0.89, 0.59, 0.09)), center * visibility * step(4.0, radius));
			ALBEDO = mix(ALBEDO, vec3(0.73, 0.74, 0.72), max(edge, dash) * visibility);
		}
		ALBEDO *= 1.0 - wetness * 0.35;
		ROUGHNESS = mix(0.89, 0.23 + wear * 0.15, wetness);
		if (night > 0.0 && radius >= 2.0) {
			// Signed across / along metres; match the lamp row in streets.gd.
			float nearby = bulb_visibility(length(VERTEX));
			float y = mod(UV.y + 9.0, 76.0);
			// Local Bay pools sit 1 m from the edge; streamed bulbs sit 0.6 m in.
			float verge = (y < 38.0 ? 1.0 : -1.0) * (radius - mix(1.0, 0.6, nearby));
			vec2 delta = vec2(verge - UV.x, 19.0 - mod(y, 38.0));
			vec2 spread = delta / vec2(8.0, 10.0 + wetness * mix(7.0, 3.0, nearby));
			float pool = exp(-dot(spread, spread));
			pool *= 1.0 - nearby * smoothstep(13.0, 19.0, abs(delta.y));
			float glint = 0.0;
			if (wetness > 0.0) {
				// Map the nearest lamp into view space using the ribbon's
				// local UV frame. The reflection follows the eye, not the road.
				vec2 dx = dFdx(UV);
				vec2 dy = dFdy(UV);
				float det = dx.x * dy.y - dy.x * dx.y;
				vec2 shift = vec2(delta.x * dy.y - delta.y * dy.x, delta.y * dx.x - delta.x * dx.y);
				shift *= sign(det) / max(abs(det), 0.000001);
				vec3 lamp = 6.0 * NORMAL + dFdx(VERTEX) * shift.x + dFdy(VERTEX) * shift.y;
				float spec = max(0.0, dot(reflect(-VIEW, NORMAL), normalize(lamp)));
				glint = wetness * pow(spec, 25.0) * (1.0 + wear);
			}
			// As the bulbs fade, hand off to the same amber pavement response
			// as region/roads.gdshader, without a new cutoff at the tile edge.
			vec2 world = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xz;
			vec3 tint = mix(BAY_AMBER, streetlight_tint(world), nearby);
			EMISSION = night * tint * (0.28 * (0.055 + pool) + pool * glint);
		}
	} else if (horizontal > 0.5) {
		vec3 finish;
		float pitched = 1.0;
		if (stone) {
			finish = zinc(UV, seed, pixel);
			ROUGHNESS = 0.56;
		} else if (building.x > 0.0 || informal) {
			if (rio) { finish = rio_roof(UV, seed, pixel, informal, pitched); }
			else { finish = cape ? cape_roof(UV, seed, pixel) : shingles(UV, seed, pixel); }
			// Tilt the lighting on either side of the ridge. Recover the roof's
			// across-slope direction in view space, not relative to the camera.
			vec2 dx = dFdx(UV);
			vec2 dy = dFdy(UV);
			vec3 across = dFdy(VERTEX) * dx.x - dFdx(VERTEX) * dy.x;
			float orientation = sign(dx.x * dy.y - dy.x * dx.y);
			float slope = 2.0 * smoothstep(-0.15 - pixel, 0.15 + pixel, UV.y) - 1.0;
			across /= max(length(across), 0.000001);
			NORMAL = normalize(NORMAL + 0.42 * pitched * slope * orientation * across);
		} else {
			finish = flat_roof(UV, seed, pixel);
			if (cape) { finish = mix(finish, vec3(dot(finish, vec3(0.33))), 0.4) * 0.68; }
			if (rio) { finish = mix(finish, vec3(0.30, 0.285, 0.26), 0.55) * (0.86 + 0.5 * mottling(UV / 9.0 + seed * 17.0)); }
			ROUGHNESS = mix(0.83, 0.54, step(0.36, seed) - step(0.64, seed));
		}
		float stains = mottling(UV / 5.3 + seed * 35.0);
		ALBEDO = finish * (1.0 + 0.3 * stains * (1.0 - smoothstep(2.0, 6.0, pixel)));
	} else {
		float height = building.y;
		float office = stone ? 0.0 : smoothstep(17.0, 46.0, height);
		// Most towers in Rio are apartments with a balcony on every floor.
		float flats = rio ? step(0.24, fract(seed * 151.0)) * step(11.0, height) : 0.0;
		office *= 1.0 - flats;
		float curtain = smoothstep(cape || rio ? 0.66 : 0.32, cape || rio ? 0.94 : 0.79, seed) * office;
		float floors = max(1.0, round(height / mix(3.1, 3.8, office)));
		vec2 pitch = vec2(mix(3.4, 2.3, office), height / floors);
		if (stone) { pitch.x = 2.85; }
		vec2 cells = UV / pitch;
		vec2 inset = abs(fract(cells) - 0.5);
		vec2 edge = mix(vec2(0.21 + 0.095 * seed, 0.27), vec2(0.39, 0.33), office);
		edge = mix(edge, vec2(0.475, 0.43), curtain);
		float balcony = flats * step(0.38, fract(seed * 263.0));
		if (balcony > 0.0) { edge = vec2(0.445, 0.31); }
		if (informal) { edge = vec2(0.17, 0.20); }
		bool attic = stone && cells.y >= floors - 1.0;
		if (stone) { edge = attic ? vec2(0.17, 0.24) : vec2(0.21, 0.35); }
		// Once a row or column is subpixel, replace it with its average
		// coverage rather than letting it flicker during motion.
		vec2 keep = 1.0 - smoothstep(vec2(0.2), vec2(0.85), footprint / pitch);
		vec2 pane = 1.0 - smoothstep(edge - 0.035, edge + 0.035, inset);
		vec2 coverage = mix(2.0 * edge, pane, keep);
		float windows = coverage.x * coverage.y * step(0.0, UV.y) * step(2.1, height);
		float detail = min(keep.x, keep.y);
		float room = sample_cell(floor(cells) + seed * 93.0 + side);
		float shade = 0.59 + 0.41 * smoothstep(0.0, height * 0.86, UV.y);
		float tint = sample_cell(vec2(seed, 0.67));
		vec3 paint = mix(vec3(0.32, 0.24, 0.19), COLOR.rgb * 1.13, tint);
		paint = mix(paint, vec3(0.31, 0.34, 0.36), smoothstep(0.61, 0.86, seed));
		if (cape) { paint = cape_wall(seed, height, terrace); }
		if (rio) { paint = rio_wall(seed, height, informal); }
		if (stone) {
			paint = mix(vec3(0.38, 0.31, 0.24), vec3(0.67, 0.60, 0.49), tint);
			if (attic) { paint = zinc(UV, seed, pixel); }
		}
		paint *= 1.0 - 0.31 * keep.y * smoothstep(0.425, 0.48, inset.y);
		vec3 glass = mix(vec3(0.043, 0.058, 0.078), vec3(0.065, 0.134, 0.19), curtain);
		glass *= 1.0 + detail * (room - 0.5) * 0.93;
		float sash = 1.0 - smoothstep(0.008, 0.024, min(inset.x, inset.y));
		glass = mix(glass, paint * 0.76, sash * (1.0 - curtain) * (1.0 - smoothstep(0.05, 0.29, pixel)));
		float fresnel = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 4.0);
		glass += vec3(0.08, 0.13, 0.18) * fresnel;
		ALBEDO = mix(paint, glass, windows) * shade;
		if (balcony > 0.0) {
			// A pale parapet in front of each recess, which it leaves in shadow.
			float rise = fract(cells.y);
			float front = step(rise, 0.34) * coverage.x * step(1.0, cells.y);
			float under = smoothstep(0.62, 0.9, rise) * windows;
			vec3 rail = mix(vec3(0.53, 0.52, 0.49), vec3(0.17, 0.25, 0.26), step(0.62, fract(seed * 877.0)));
			ALBEDO = mix(ALBEDO, rail * shade, 0.85 * front * keep.y);
			ALBEDO *= 1.0 - 0.45 * under * keep.y;
		}
		if (stone && !attic) {
			// Continuous wrought-iron balconies at the piano nobile and
			// below the attic. Filter the balusters at flight distances.
			float storey = floor(cells.y);
			if (storey == 2.0 || storey == floors - 2.0) {
				float rail = 1.0 - smoothstep(0.015, 0.06, abs(fract(cells.y) - 0.32));
				float bars = mix(0.27, step(0.73, fract(UV.x * 5.0)), 1.0 - smoothstep(0.02, 0.1, pixel));
				ALBEDO *= 1.0 - 0.79 * max(rail, bars * step(fract(cells.y), 0.32)) * keep.y;
			}
		}
		ROUGHNESS = mix(0.89, 0.26 - 0.12 * curtain, windows);
		METALLIC = windows * (0.19 + 0.38 * curtain);

		float late = hour < 6.0 ? 1.0 : smoothstep(19.0, 23.8, hour);
		float occupied = mix(0.47 - 0.23 * late, 0.66 - 0.53 * late, office);
		float lit = smoothstep(0.97 - occupied, 1.03 - occupied, room);
		vec3 light = mix(vec3(1.4, 0.68, 0.24), vec3(0.73, 1.04, 1.35), office);
		float average = occupied * 0.6;
		if (avenues && office > 0.0 && night > 0.0) {
			// A Manhattan skyline stays legible beyond individual window range.
			// Keep groups of occupied floors until even those become subpixel.
			float band = sample_cell(vec2(seed * 43.0, floor(cells.y / 3.0)));
			float district = smoothstep(0.18, 0.88, tint);
			float strip = 1.0 - smoothstep(0.62, 1.9, footprint.y / pitch.y);
			average *= mix(1.0, (0.08 + 0.82 * district) * mix(1.0, 0.15 + band * 1.8, strip), office);
			light = mix(light, vec3(1.25, 0.81, 0.39), office * seed);
		}
		EMISSION = light * mix(average, lit, detail) * windows * night * (0.34 + 0.54 * office);
	}
	if (seed != 0.0) {
		vec3 offset = mat3(INV_VIEW_MATRIX) * VERTEX;
		haze_land(length(offset.xz), ALBEDO, EMISSION, SPECULAR);
	}
}
