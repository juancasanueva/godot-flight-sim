shader_type spatial;
#include "res://scenery/terrain/pages.gdshaderinc"
uniform float night = 0.0;
uniform float wetness = 0.0;

#define BAY_GROUND
#include "res://scenery/relief/road_height.gdshaderinc"

uniform sampler2D bay : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D city : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D marin : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D presidio : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D downtown : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D strait : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D port : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D turf : filter_linear_mipmap, repeat_disable;
uniform sampler2D field : repeat_enable, filter_linear;
uniform vec3 sun = vec3(0.0);

#include "res://sky/cover.gdshaderinc"
#include "res://sky/horizon.gdshaderinc"
#include "res://scenery/region/glow.gdshaderinc"
#include "res://scenery/lights/streets.gdshaderinc"
#include "res://scenery/sf/shore/edge.gdshaderinc"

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
		float collapse = grid_collapse(i, point, camera, aircraft);
		grid = mix(grid, parent, collapse);
	}
	vec2 map = grid * step_m + vec2(8.0 * step_m);
	float weight = smoothstep(0.0, feather, edge_distance(map));
	map -= vec2(step_m * weight); // fine texel centres
	VERTEX.xz = map - gate_uv * span - MODEL_MATRIX[3].xz;
	UV = map / span;
	altitude = elevation(map);
	VERTEX.y = altitude;
	NORMAL = relief_normal(map, step_m, weight);
	steepness = length(NORMAL.xz);
	// Sub-sample stone relief only on dry slopes. Keep streets and the
	// sea-level contour anchored to the source terrain.
	vec2 local = map - gate_uv * span;
	float jet_range = distance(vec3(local.x, altitude, local.y), aircraft_focus) / aircraft_scale;
	float range_m = min(length(grid * step_m - camera.xz), jet_range);
	float ridges = ridge_strength(steepness, altitude, range_m);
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
	vec2 at_edge = edge_field(UV * span, span, texture(relief, UV));
	if (at_edge.x > 0.0) {
		discard;
	}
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
	float haven = sheltered(p + gate_uv * span, span);
	shore *= 1.0 - haven;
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
	land = quay(land, aerial, micro, p, at_edge.x, haven * (1.0 - rock) * (1.0 - graded));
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
	still_water(p, smoothstep(-0.6, 0.6, at_edge.y), field, night, VIEW_MATRIX, VIEW, length(VERTEX),
			ALBEDO, NORMAL, EMISSION, ROUGHNESS);
	// Hills rise above the low marine layer. Delay their fade without
	// exposing the survey edge or breaking the waterline match.
	float range_m = distance(p, CAMERA_POSITION_WORLD.xz) / horizon_reach;
	float high_ground = smoothstep(25.0, 210.0, altitude);
	float clear_day = (1.0 - night) * (1.0 - smoothstep(0.0, 0.1, wetness));
	float lift = 4200.0 * high_ground * clear_day * (1.0 - smoothstep(15500.0, 21500.0, range_m));
	// Thin only the middle of the distant haze, keeping both ends of
	// the fade and the waterline unchanged.
	float haze_range = range_m - lift;
	float linear_fade = clamp((haze_range - 9500.0) / 12000.0, 0.0, 1.0);
	float fade = mix(linear_fade, horizon_haze(haze_range * horizon_reach), 0.5);
	float thinning = 32000.0 * fade * (1.0 - fade);
	// Cap the delay before scaling it so partial daylight cannot reverse the fade.
	thinning = min(thinning, 12000.0 * linear_fade) * clear_day * smoothstep(0.0, 12.0, altitude);
	// Beyond the shoreline fade, keep the East Bay hills visible through
	// clear air. Feather the actual survey boundary, not a camera-facing ring.
	vec2 margin = min(UV, 1.0 - UV) * span;
	float interior = smoothstep(100.0, 1300.0, min(margin.x, margin.y));
	// Ease the remaining terrain color into full haze over the last 3 km.
	float visibility = 1.0 - smoothstep(47000.0, 50000.0, range_m * horizon_reach);
	float ridge = smoothstep(0.0, 20.0, altitude) * clear_day * interior * visibility;
	// Mute sunlit grass so the distant crest still reads against the noon sky.
	ALBEDO *= mix(vec3(1.0), vec3(0.78, 0.84, 0.96), ridge * smoothstep(18000.0, 25000.0, range_m));
	float land_range = min(haze_range - thinning, 21500.0);
	// Cap the extra ridge haze at 32 km. Atmospheric fog still builds
	// with distance until the final 47–50 km transition takes over.
	float ridge_range = 9500.0 + (clamp(range_m, 17500.0, 32000.0) - 17500.0) * 0.5;
	haze_land(mix(land_range, min(land_range, ridge_range), ridge) * horizon_reach, ALBEDO, EMISSION, SPECULAR);
}
