shader_type spatial;
// Table Mountain sandstone, fynbos and the sandy Flats over a 10 m photograph.
// Shares its uniforms with nyc/terrain/ground.gdshader, minus the photo inset.

uniform sampler2D relief : filter_linear, repeat_disable;
uniform sampler2D region : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D micro : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D field : repeat_enable, filter_linear;
uniform vec3 sun = vec3(0.0);
uniform float night = 0.0;
uniform float wetness = 0.0;
uniform vec2 origin;
uniform vec2 span;
#include "res://sky/cover.gdshaderinc"
#include "res://sky/horizon.gdshaderinc"

varying vec3 world;
varying vec3 slope;

float height_at(vec2 p) {
	return dot(textureLod(relief, p, 0.0).rg, vec2(256.0, 1.0)) * (255.0 / 16.0) - 16.0;
}

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	UV = (world.xz - origin) / span;
	world.y = height_at(UV);
	VERTEX.y = world.y;
	vec2 d = 1.0 / vec2(textureSize(relief, 0));
	NORMAL = normalize(vec3(
			height_at(UV - vec2(d.x, 0.0)) - height_at(UV + vec2(d.x, 0.0)),
			2.0 * span.x * d.x,
			height_at(UV - vec2(0.0, d.y)) - height_at(UV + vec2(0.0, d.y))));
	slope = NORMAL;
}

vec3 grain(vec2 p) {
	return texture(micro, p).rgb - 0.5;
}

// Project one pattern on the two vertical planes, so it never stretches
// down a cliff the way the photograph does.
vec3 wall(vec2 facing, float along_m, float up_m) {
	return grain(vec2(world.z / along_m, world.y / up_m)) * facing.x
			+ grain(vec2(world.x / along_m + 0.37, world.y / up_m)) * facing.y;
}

void fragment() {
	vec2 p = world.xz;
	float altitude = world.y;
	vec3 n = normalize(slope);
	float steepness = length(n.xz);
	vec2 facing = abs(n.xz) / max(abs(n.x) + abs(n.z), 0.0001);

	vec3 aerial = textureGrad(region, UV, dFdx(UV) * 0.8, dFdy(UV) * 0.8).rgb;
	// Pull the bleached roofs and red soils of the satellite scene back
	// toward the exposure used by the rest of the simulator.
	float luma = dot(aerial, vec3(0.3, 0.59, 0.11));
	aerial = mix(vec3(luma), aerial, 0.84) * (1.0 - 0.52 * smoothstep(0.16, 0.8, luma));
	float grass = smoothstep(0.004, 0.04, aerial.g - max(aerial.b, aerial.r * 0.93));

	vec3 broad = grain(p / vec2(480.0, 330.0));
	vec3 mid = grain(p.yx / 94.0).grb;
	vec3 fine = grain(p / 17.0);
	vec3 close = grain(p.yx / 3.7);
	float grit = broad.b * 0.6 + mid.b * 0.55 + fine.b * 0.4;

	vec2 survey = texture(relief, UV).ba;
	float streets = survey.y * (1.0 - survey.x);

	// Wild slopes: grey-green restios, darker proteas and bleached rock.
	float wild = smoothstep(90.0, 240.0, altitude + 90.0 * broad.b) + smoothstep(0.16, 0.3, steepness);
	wild = clamp(wild, 0.0, 1.0) * (1.0 - streets);
	float bush = smoothstep(-0.08, 0.16, fine.b * 0.9 + mid.b * 0.8 + close.b * 0.35);
	vec3 fynbos = mix(vec3(0.165, 0.158, 0.088), vec3(0.052, 0.076, 0.036), bush);
	vec3 land = aerial * mix(vec3(1.0), vec3(0.98, 1.05, 0.82), grass);
	land = mix(land, mix(land, fynbos, 0.52) * (1.0 + 0.7 * mid.b), wild);

	// Sandstone beds of uneven thickness, broken along the wall and cut by
	// steep gullies. Level bedding with equal spacing would read as contours.
	float bedding = altitude + 13.0 * sin(altitude / 41.0) + 7.0 * sin(altitude / 17.3 + 1.7)
			+ 26.0 * broad.b + 12.0 * mid.r;
	vec3 beds = wall(facing, 520.0, 71.0);
	vec3 blocks = wall(facing, 73.0, 33.0);
	vec3 chips = wall(facing, 15.0, 9.0);
	vec3 gullies = wall(facing, 230.0, 1900.0);
	vec3 streaks = wall(facing, 47.0, 560.0);
	float level = bedding / 44.0;
	float seam = abs(fract(level) - 0.5);
	float broken = smoothstep(-0.10, 0.14, beds.r + 0.6 * blocks.g + 0.35 * sin(floor(level) * 5.1));
	float ledge = smoothstep(0.33, 0.5, seam + 0.14 * blocks.b) * broken * (1.0 - smoothstep(0.2, 0.8, fwidth(level)));
	float ravine = smoothstep(0.03, 0.24, gullies.b + 0.3 * streaks.b);
	float bluff = smoothstep(0.55, 0.74, steepness + 0.36 * beds.b + 0.20 * blocks.b + 0.12 * mid.b);
	// Loose ground and the granite below the mountain expose less stone.
	float sandstone = bluff * smoothstep(170.0, 430.0, altitude + 160.0 * broad.b);
	float crag = max(sandstone, bluff * 0.62);
	vec3 pale = mix(vec3(0.125, 0.12, 0.112), vec3(0.275, 0.25, 0.212), clamp(0.5 + beds.b * 1.9 + blocks.r * 0.6, 0.0, 1.0));
	vec3 stone = mix(pale, vec3(0.255, 0.155, 0.085), smoothstep(0.04, 0.3, streaks.r + 0.5 * beds.g) * 0.5);
	stone = mix(stone, aerial * 0.8, 0.22);
	stone *= 1.0 - 0.5 * smoothstep(0.03, 0.27, streaks.b + 0.25 * blocks.b);
	stone *= (1.0 + 1.0 * blocks.b + 0.7 * chips.b) * (1.0 - 0.38 * ledge) * (1.0 - 0.5 * ravine);
	// Bushes root on ledges and follow the gullies up between the walls.
	float rooted = max(ledge * smoothstep(-0.02, 0.16, mid.b + fine.b), ravine * smoothstep(0.0, 0.18, fine.b + mid.g));
	rooted *= 1.0 - smoothstep(0.82, 0.95, steepness);
	land = mix(land, mix(stone, fynbos * 0.85, rooted * 0.85), crag * 0.95);
	// Flat summit: weathered grey pavement between low scrub.
	float summit = smoothstep(640.0, 860.0, altitude) * (1.0 - smoothstep(0.2, 0.42, steepness));
	float pavement = smoothstep(0.03, 0.2, fine.r + 0.7 * mid.b);
	land = mix(land, vec3(0.225, 0.215, 0.195) * (1.0 + 0.9 * close.b), summit * pavement * 0.7);
	// Boulder scree at the foot of the walls.
	float scree = smoothstep(0.36, 0.5, steepness) * (1.0 - crag) * smoothstep(240.0, 420.0, altitude);
	land = mix(land, vec3(0.20, 0.185, 0.16), scree * smoothstep(0.1, 0.24, fine.b + close.r * 0.6) * 0.7);

	// White beaches and dunes, wet at the waterline; granite where steep.
	float low = 1.0 - smoothstep(2.6, 8.5, altitude + 3.0 * broad.b);
	float bright = smoothstep(0.24, 0.42, luma) * (1.0 - grass);
	float dry = smoothstep(0.2, 1.9, altitude + 1.4 * grit);
	float sandy = low * bright * (1.0 - smoothstep(0.14, 0.4, steepness)) * (1.0 - streets);
	float ripple = p.x * 5.0 + p.y * 9.0 + broad.b * 17.0 + mid.b * 5.0;
	float dunes = sin(ripple) * (1.0 - smoothstep(1.0, 3.14, fwidth(ripple)));
	land = mix(land, mix(vec3(0.21, 0.175, 0.13), vec3(0.62, 0.55, 0.44), dry) * (1.0 + 0.06 * dunes), sandy * 0.85);
	float tide = (1.0 - smoothstep(0.3, 2.4, altitude + 2.0 * grit)) * (1.0 - sandy);
	land = mix(land, vec3(0.17, 0.15, 0.125) * (1.0 + mid.b), tide * 0.8);

	// Pavement, yards and distant roofs. The satellite blends whole suburbs
	// into pale pink sand; break it into grey-brown plots of house size.
	float urban = (1.0 - wild) * (1.0 - 0.8 * grass) * (1.0 - crag) * (1.0 - sandy) * (1.0 - tide);
	float tone = dot(land, vec3(0.3, 0.59, 0.11));
	land = mix(land, tone * vec3(0.98, 0.95, 0.88) * 0.66, urban * 0.7);
	land *= 1.0 + urban * (0.75 * fine.r + 0.5 * mid.r + 0.3 * close.g);

	land = mix(land, vec3(0.205, 0.192, 0.093), 0.92 * survey.x);
	float wet = wetness * streets;
	float natural = max(max(grass, wild), max(crag, sandy * 0.3));
	float texture_gain = fine.b * (0.30 + 0.5 * natural) + close.b * (0.24 + 0.42 * natural) + grit * 0.22;
	ALBEDO = max(land, vec3(0.0)) * 0.76 * (1.0 + texture_gain * (1.0 - 0.6 * survey.x)) * (1.0 - 0.35 * wet);
	if (sun.y > 0.0) {
		ALBEDO *= cloud_light(world, sun, cloud_time);
	}

	// Relief in world space: scrub everywhere, beds and joints on the walls.
	vec2 scrub = (mid.rg * 0.30 + fine.rg * 0.34 + close.rg * 0.22) * (0.35 + 0.65 * natural) * (1.0 - crag);
	vec3 bump = vec3(scrub.x, 0.0, scrub.y);
	vec2 across = vec2(-n.z, n.x);
	float joint = blocks.r * 0.85 + chips.r * 0.4 + streaks.g * 0.7;
	bump += (vec3(across.x, 0.0, across.y) * joint
			+ vec3(across.y, 0.0, -across.x) * gullies.r * 1.6
			+ vec3(0.0, beds.g + blocks.g * 0.9 + 0.35 * ledge, 0.0)) * crag;
	NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX) * bump);
	ROUGHNESS = mix(mix(0.95, 0.45, tide * (1.0 - dry)), 0.22, wet);
	EMISSION = vec3(1.0, 0.58, 0.24) * night * streets * (0.17 + wet * 0.18);

	// Low ground meets the ocean's haze at 21.5 km. In clear daylight the
	// mountains stay visible across the survey, feathered at its edge.
	float range_m = distance(p, CAMERA_POSITION_WORLD.xz);
	vec2 margin = min(UV, 1.0 - UV) * span;
	float interior = smoothstep(100.0, 1300.0, min(margin.x, margin.y));
	float clear_day = (1.0 - night) * (1.0 - smoothstep(0.0, 0.1, wetness));
	float ridge = smoothstep(15.0, 120.0, altitude) * clear_day * interior
			* (1.0 - smoothstep(42000.0, 47000.0, range_m));
	float ridge_range = 9500.0 + (clamp(range_m, 15500.0, 32000.0) - 15500.0) * 0.45;
	haze_land(mix(range_m, min(range_m, ridge_range * horizon_reach), ridge), ALBEDO, EMISSION, SPECULAR);
}
