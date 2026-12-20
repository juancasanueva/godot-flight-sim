shader_type spatial;
#include "res://scenery/terrain/pages.gdshaderinc"
uniform float night = 0.0;
uniform float wetness = 0.0;

#include "res://scenery/relief/height.gdshaderinc"

uniform sampler2D bay : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D city : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D marin : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D presidio : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D downtown : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D strait : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D port : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D turf : filter_linear_mipmap, repeat_disable;
uniform sampler2D micro : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float lod_limits[6];
uniform float aircraft_limits[6];
uniform vec4 city_bounds;
uniform sampler2D field : repeat_enable, filter_linear;
uniform vec3 sun = vec3(0.0);

#include "res://sky/cover.gdshaderinc"
#include "res://sky/horizon.gdshaderinc"
#include "res://scenery/region/glow.gdshaderinc"
#include "res://scenery/lights/streets.gdshaderinc"

varying float altitude;
varying float steepness;

void vertex() {
	// Work on the same integer lattice on both sides of each patch.
	// Use the main camera even in shadow passes. A vertex arriving at a
	// parent grid point follows that point through later transitions.
	vec2 position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
	float step_m = span / 20480.0;
	vec2 origin = gate_uv * span - vec2(8.0 * step_m);
	vec2 grid = round((position + origin) / step_m);
	vec3 camera = MAIN_CAM_INV_VIEW_MATRIX[3].xyz;
	camera.xz += origin;
	vec3 aircraft = aircraft_focus;
	aircraft.xz += origin;
	for (int i = 0; i < 6; i++) {
		float stride = float(2 << i);
		vec2 parent = floor(grid / stride + 0.25) * stride;
		vec2 point = grid * step_m;
		vec3 lattice_point = vec3(point.x, 0.0, point.y);
		float dist = distance(lattice_point, camera);
		float jet_dist = distance(lattice_point, aircraft) / aircraft_scale;
		float collapse = smoothstep(0.75 * lod_limits[i], lod_limits[i], dist);
		// Retire a row only once both views have collapsed it (tiles.gd).
		collapse = min(collapse, smoothstep(0.75 * aircraft_limits[i], aircraft_limits[i], jet_dist));
		if (i < 4) {
			// Return to the base spacing at all four inset boundaries.
			float edge = edge_distance(point);
			if (i >= 2) {
				vec2 city_edge = min(point - city_bounds.xy, city_bounds.zw - point);
				edge = max(edge, min(city_edge.x, city_edge.y));
			}
			collapse = max(collapse, 1.0 - smoothstep(0.0, feather, edge));
		}
		grid = mix(grid, parent, collapse);
	}
	vec2 map = grid * step_m + vec2(8.0 * step_m);
	float weight = smoothstep(0.0, feather, edge_distance(map));
	map -= vec2(step_m * weight); // fine texel centres
	VERTEX.xz = map - gate_uv * span - MODEL_MATRIX[3].xz;
	UV = map / span;
	altitude = elevation(map);
	VERTEX.y = altitude;
	vec2 d = vec2(mix(16.0, 2.0, weight) * step_m, 0.0);
	NORMAL = normalize(vec3(
		elevation(map - d.xy) - elevation(map + d.xy),
		2.0 * d.x,
		elevation(map - d.yx) - elevation(map + d.yx)));
	steepness = length(NORMAL.xz);
	// Sub-sample stone relief only on dry slopes. Keep streets and the
	// sea-level contour anchored to the source terrain.
	vec2 local = map - gate_uv * span;
	float jet_range = distance(vec3(local.x, altitude, local.y), aircraft_focus) / aircraft_scale;
	float range_m = min(length(grid * step_m - camera.xz), jet_range);
	float ridges = smoothstep(0.18, 0.60, steepness) * smoothstep(3.0, 12.0, altitude)
			* (1.0 - smoothstep(260.0, 940.0, range_m));
	if (ridges > 0.0) {
		vec3 rock = textureLod(micro, local.yx / 94.0, 2.0).grb - 0.5;
		VERTEX.y += 1.5 * rock.z * ridges;
		NORMAL = normalize(NORMAL + vec3(rock.x, 0.0, rock.y) * ridges * 0.46);
	}
}

// Offsets and sizes in zoom-16 tiles from the bay raster's top-left corner.
// Keep derivative calculations outside the branch so anisotropic filtering also works at borders.
vec3 inset(vec3 base, sampler2D photo, vec2 tiles, vec2 origin, vec2 size) {
	vec2 uv = (tiles - origin) / size;
	vec2 dx = dFdx(uv) * PHOTO_GRAD;
	vec2 dy = dFdy(uv) * PHOTO_GRAD;
	vec2 edge = min(uv, 1.0 - uv) * size;
	float distance_to_edge = min(edge.x, edge.y);
	if (distance_to_edge > 0.0) {
		vec3 sample_color = textureGrad(photo, uv, dx, dy).rgb;
		return mix(base, sample_color, smoothstep(0.0, 0.19, distance_to_edge));
	}
	return base;
}

void fragment() {
	vec2 tiles = UV * 80.0;
	vec3 aerial = textureGrad(bay, UV, dFdx(UV) * PHOTO_GRAD, dFdy(UV) * PHOTO_GRAD).rgb;
	aerial = inset(aerial, city, tiles, vec2(14.0, 32.0), vec2(32.0));
	aerial = inset(aerial, marin, tiles, vec2(12.0, 28.0), vec2(16.0, 12.0));
	aerial = inset(aerial, presidio, tiles, vec2(16.0, 42.0), vec2(16.0, 12.0));
	aerial = inset(aerial, downtown, tiles, vec2(32.0, 42.0), vec2(12.0));
	aerial = inset(aerial, strait, tiles, vec2(29.0, 37.0), vec2(15.0, 5.0));
	aerial = inset(aerial, port, tiles, vec2(44.0, 37.0), vec2(16.0, 15.0));

	// Two scales of ridged noise: RG stores the surface gradient, B the relief.
	vec2 p = (UV - gate_uv) * span;
	aerial = cached_photo(aerial, p);
	vec3 strata = texture(micro, p / vec2(480.0, 330.0)).rgb - 0.5;
	vec3 grain = texture(micro, p.yx / 94.0).grb - 0.5;
	float grit = strata.b * 0.72 + grain.b * 0.52;
	float grass = smoothstep(0.008, 0.053, aerial.g - aerial.b);
	// Project tilted beds in elevation as well as plan so steep walls
	// retain detail even when several metres share one aerial texel.
	vec2 face = vec2(p.x - 0.72 * p.y, altitude + 0.16 * p.x + 0.08 * p.y);
	vec3 beds = texture(micro, face / vec2(80.0, 29.0) + strata.rg * 0.08).rgb - 0.5;
	float rock = smoothstep(0.38, 0.72, steepness - 0.28 * strata.b + 0.16 * beds.b);
	float shore = 1.0 - smoothstep(0.4, 3.8, altitude + 2.4 * grit);
	float dry = smoothstep(0.3, 1.7, altitude + grit);
	// Wind-combed sand only on the Pacific side. Mip it out before
	// the spacing projects to less than two fragments.
	float beach = (1.0 - smoothstep(-1600.0, -600.0, p.x)) *
			(1.0 - smoothstep(0.10, 0.39, steepness)) * (1.0 - smoothstep(1.3, 5.2, altitude));
	float ripple = p.x * 13.0 + p.y * 2.0 + strata.b * 17.0 + grain.b * 4.0;
	float dunes = sin(ripple) * (1.0 - smoothstep(1.0, 3.14, fwidth(ripple)));
	float detail = max(max(grass, rock), shore);

	// Preserve streets and rooftops. Break up green hills and expose stone
	// at high grades, with a damp band where the shore meets the ocean.
	vec3 land = aerial * mix(vec3(1.0), vec3(1.08, 1.04, 0.86), grass);
	land = mix(land, vec3(0.25, 0.205, 0.147) * mix(0.46, 1.0, dry), shore);
	vec3 stone = mix(vec3(0.085, 0.069, 0.064), vec3(0.27, 0.24, 0.215), 0.46 + strata.b);
	stone *= (1.0 + 1.25 * beds.b) * mix(0.44, 1.0, dry);
	land = mix(land, stone, rock * 0.91);
	vec3 sand = mix(vec3(0.16, 0.117, 0.076), vec3(0.55, 0.43, 0.29), dry);
	land = mix(land, sand * (1.0 + dunes * 0.11), beach);

	// Fairway mowing lines follow the course, not the camera. The two
	// smaller channels mark putting surfaces and adjacent sand traps.
	vec3 course = texture(turf, (tiles - vec2(16.0, 42.0)) / vec2(16.0, 12.0)).rgb;
	float mower = dot(p, vec2(0.43, 0.29));
	float stripes = sin(mower) * (1.0 - smoothstep(1.0, 3.14, fwidth(mower)));
	land = mix(land, vec3(0.133, 0.209, 0.043) * (1.0 + 0.15 * stripes), course.r * 0.69);
	land = mix(land, vec3(0.225, 0.344, 0.081), course.g);
	land = mix(land, vec3(0.51, 0.445, 0.32), course.b);
	float graded = texture(relief, UV).b;
	land = mix(land, vec3(0.205, 0.192, 0.093), graded * 0.92);
	vec3 fine = close_grain(micro, vec3(p.x, altitude, p.y), grit);
	fine *= 0.16 + 0.64 * detail + 0.2 * rock;
	land *= 1.0 + fine.b * 0.74;
	ALBEDO = land * 0.72 * (1.0 + grit * (0.10 + detail * 0.72 + rock * 0.58));
	if (sun.y > 0.0) {
		ALBEDO *= cloud_light(vec3(p.x, altitude, p.y), sun, cloud_time);
	}
	vec2 gradient = (strata.rg + grain.rg * 0.67) * (detail * 0.32 + rock * 0.68);
	gradient += fine.rg * 0.62;
	NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX) * vec3(gradient.x, rock * beds.g * 0.6, gradient.y));
	float wet_road = 0.0;
	if (night > 0.0 || wetness > 0.0) {
		vec2 road_uv = street_uv(p);
		float road = max(texture(streets, road_uv).r, regional_light(p)) * (1.0 - graded);
		wet_road = wetness * smoothstep(0.013, 0.54, road);
		ALBEDO *= 1.0 - 0.29 * wet_road;
		EMISSION = street_light(p, road);
		vec2 ray = (mat3(INV_VIEW_MATRIX) * VIEW).xz;
		float reflection = texture(streets, road_uv - ray * (9.0 / 16384.0)).r;
		EMISSION += vec3(1.7,0.79,0.32) * reflection * wet_road * night;
	}
	ROUGHNESS = 0.94 - shore * (1.0 - dry) * (0.45 + 0.22 * rock);
	ROUGHNESS = mix(ROUGHNESS, 0.16, wet_road);
	haze_land(distance(p, CAMERA_POSITION_WORLD.xz), ALBEDO, EMISSION, SPECULAR);
}
