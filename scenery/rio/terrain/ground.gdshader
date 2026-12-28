shader_type spatial;
// Granite domes, Atlantic forest, beaches and dense suburbs over a 10 m
// photograph. Shares its uniforms with nyc/terrain/ground.gdshader, minus
// the photo inset. Layers of `peaks` refine the landmark mountains.

uniform sampler2D relief : filter_linear, repeat_disable;
uniform sampler2DArray peaks : filter_linear, repeat_disable;
// Corner and size of each layer in world metres.
uniform vec4 peak_area[4];
uniform vec2 peak_texels = vec2(313.0, 265.0);
instance uniform int peak = -1;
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

vec2 crag(ivec2 at) {
	return texelFetch(peaks, ivec3(clamp(at, ivec2(0), ivec2(peak_texels) - 1), peak), 0).rg;
}

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	UV = (world.xz - origin) / span;
	vec2 d = 1.0 / vec2(textureSize(relief, 0));
	vec3 normal = normalize(vec3(
			height_at(UV - vec2(d.x, 0.0)) - height_at(UV + vec2(d.x, 0.0)),
			2.0 * span.x * d.x,
			height_at(UV - vec2(0.0, d.y)) - height_at(UV + vec2(0.0, d.y))));
	if (peak >= 0) {
		vec4 area = peak_area[peak];
		vec2 pitch = area.zw / (peak_texels - 1.0);
		ivec2 at = ivec2(round((world.xz - area.xy) / pitch));
		vec2 here = crag(at);
		world.y = here.r;
		vec3 fine = normalize(vec3(
				crag(at - ivec2(1, 0)).r - crag(at + ivec2(1, 0)).r, 2.0 * pitch.x,
				crag(at - ivec2(0, 1)).r - crag(at + ivec2(0, 1)).r));
		normal = normalize(mix(normal, fine, here.g));
	} else {
		world.y = height_at(UV);
	}
	VERTEX.y = world.y;
	NORMAL = normal;
	slope = normal;
}

vec3 grain(vec2 p) {
	return texture(micro, p).rgb - 0.5;
}

// Explicit derivatives let the branches below sample the pattern.
struct Face {
	vec2 facing;
	vec3 at;
	vec3 dx;
	vec3 dy;
};

// Project one pattern on the two vertical planes, so it never stretches
// down a cliff the way the photograph does.
vec3 wall(Face face, float along_m, float up_m) {
	vec2 size = vec2(along_m, up_m);
	vec3 result = vec3(0.0);
	if (face.facing.x > 0.02) {
		result += (textureGrad(micro, face.at.zy / size, face.dx.zy / size, face.dy.zy / size).rgb - 0.5) * face.facing.x;
	}
	if (face.facing.y > 0.02) {
		result += (textureGrad(micro, face.at.xy / size + vec2(0.37, 0.0), face.dx.xy / size, face.dy.xy / size).rgb - 0.5) * face.facing.y;
	}
	return result;
}

vec2 scatter(vec2 p) {
	vec3 q = fract(p.xyx * vec3(0.1031, 0.1030, 0.0973));
	q += dot(q, q.yzx + 33.33);
	return fract((q.xx + q.yz) * q.zy);
}

// Rounded crowns packed edge to edge: slope in xy, shade in z, tint in w.
vec4 canopy(vec2 p) {
	vec2 cell = floor(p);
	vec2 best = vec2(0.0);
	float nearest = 9.0;
	float tint = 0.0;
	for (int y = -1; y <= 1; y++) {
		for (int x = -1; x <= 1; x++) {
			vec2 at = cell + vec2(float(x), float(y));
			vec2 spot = scatter(at);
			vec2 d = p - at - 0.15 - 0.7 * spot;
			float size = 0.8 + 0.45 * spot.x;
			float r = dot(d, d) / (size * size);
			if (r < nearest) {
				nearest = r;
				best = d / size;
				tint = spot.y;
			}
		}
	}
	return vec4(best, 1.0 - smoothstep(0.08, 0.75, nearest), tint);
}

void fragment() {
	vec2 p = world.xz;
	if (peak < 0) {
		// Each inset is drawn by its own, finer mesh.
		for (int i = 0; i < 4; i++) {
			vec2 inside = min(p - peak_area[i].xy, peak_area[i].xy + peak_area[i].zw - p);
			if (min(inside.x, inside.y) > 0.4) {
				discard;
			}
		}
	}
	float altitude = world.y;
	vec3 n = normalize(slope);
	float steepness = length(n.xz);
	vec2 facing = smoothstep(vec2(0.2), vec2(0.8), abs(n.xz) / max(abs(n.x) + abs(n.z), 0.0001));
	Face face = Face(facing, world, dFdx(world), dFdy(world));
	float pixel = max(length(dFdx(p)), length(dFdy(p)));

	vec3 aerial = textureGrad(region, UV, dFdx(UV) * 0.8, dFdy(UV) * 0.8).rgb;
	float luma = dot(aerial, vec3(0.3, 0.59, 0.11));
	aerial = mix(vec3(luma), aerial, 0.88) * (1.0 - 0.5 * smoothstep(0.16, 0.8, luma));
	float green = smoothstep(0.002, 0.026, aerial.g - max(aerial.b * 1.02, aerial.r * 0.97));
	green *= smoothstep(0.8, 4.0, world.y);

	vec3 broad = grain(p / vec2(480.0, 330.0));
	vec3 mid = grain(p.yx / 94.0).grb;
	vec3 fine = grain(p / 17.0);
	vec3 close = grain(p.yx / 3.7);
	float grit = broad.b * 0.6 + mid.b * 0.55 + fine.b * 0.4;
	vec2 survey = texture(relief, UV).ba;
	float streets = survey.y * (1.0 - survey.x);

	// Hillsides are forest unless the photograph shows roofs or bare rock.
	float dark = 1.0 - smoothstep(0.085, 0.19, luma);
	float upland = smoothstep(45.0, 130.0, altitude + 60.0 * broad.b) + smoothstep(0.22, 0.42, steepness);
	float forest = clamp(max(green * mix(0.35, 1.0, dark), dark * clamp(upland, 0.0, 1.0)), 0.0, 1.0);
	forest *= smoothstep(1.5, 5.0, altitude) * (1.0 - streets) * (1.0 - survey.x);
	float lawn = green * (1.0 - forest);

	float crown_view = 1.0 - smoothstep(3.0, 11.0, pixel);
	vec4 crowns = vec4(0.0, 0.0, 0.5, 0.5);
	if (forest * crown_view > 0.01) {
		crowns = canopy(p / 13.0 + 0.35 * mid.rg + 0.12 * fine.rg);
	}
	vec3 leaves = mix(vec3(0.020, 0.043, 0.014), vec3(0.056, 0.094, 0.024),
			clamp(0.42 + 1.1 * mid.b + 0.8 * broad.g + (crowns.w - 0.5) * 0.7 * crown_view, 0.0, 1.0));
	// Silver embaúbas and an occasional flowering crown break the green.
	leaves = mix(leaves, vec3(0.115, 0.135, 0.085), step(0.93, crowns.w) * crown_view * 0.75);
	leaves = mix(leaves, vec3(0.15, 0.115, 0.03), step(crowns.w, 0.014) * crown_view * 0.6);
	leaves *= mix(0.9, 0.42 + 0.72 * crowns.z, crown_view) * (1.0 + 0.6 * fine.b + 0.5 * close.b);
	vec3 land = aerial * mix(vec3(1.0), vec3(0.96, 1.05, 0.80), green);
	land = mix(land, mix(leaves, land * 0.62, 0.22), forest * 0.94);

	// Rio's gneiss sheds in smooth sheets. Rain draws black lichen down it,
	// and bromeliads hold on along the few horizontal joints.
	float granite = 0.0;
	float stain = 0.0;
	float joint = 0.0;
	vec3 scar = vec3(0.0);
	if (steepness > 0.34 && altitude > 6.0) {
		vec3 beds = wall(face, 430.0, 150.0);
		vec3 blocks = wall(face, 61.0, 83.0);
		vec3 streaks = wall(face, 43.0, 1100.0);
		vec3 runs = wall(face, 12.0, 340.0);
		float cliff = smoothstep(0.73, 0.86, steepness + 0.24 * beds.b + 0.2 * blocks.b + 0.12 * mid.b);
		// The photograph also shows slabs too gentle to give themselves away.
		float slab = smoothstep(0.42, 0.6, steepness + 0.3 * blocks.b) * smoothstep(0.11, 0.2, luma)
				* (1.0 - green) * (1.0 - streets);
		granite = clamp(max(cliff * smoothstep(8.0, 30.0, altitude), slab * 0.85), 0.0, 1.0);
		vec3 stone = mix(vec3(0.088, 0.080, 0.072), vec3(0.225, 0.196, 0.164), clamp(0.5 + beds.b * 1.7 + blocks.r * 0.8, 0.0, 1.0));
		stone = mix(stone, vec3(0.235, 0.148, 0.092), smoothstep(0.03, 0.26, beds.g + 0.5 * streaks.g) * 0.6);
		stain = smoothstep(-0.03, 0.2, streaks.b + 0.5 * runs.b + 0.35 * beds.r);
		stone = mix(stone, vec3(0.030, 0.031, 0.030), stain * 0.82);
		// Pale mineral runs where water still seeps.
		stone = mix(stone, vec3(0.33, 0.31, 0.275), smoothstep(0.2, 0.34, runs.g + 0.4 * streaks.r) * 0.6);
		stone *= 1.0 + 0.55 * blocks.b + 0.5 * fine.b;
		joint = smoothstep(0.15, 0.25, beds.r + 0.5 * blocks.g);
		float rooted = joint * smoothstep(-0.05, 0.12, fine.b + mid.b) * (1.0 - smoothstep(0.90, 0.985, steepness));
		stone = mix(stone, leaves * 1.15, rooted * 0.9);
		land = mix(land, stone, granite);
		vec2 across = vec2(-n.z, n.x);
		scar = (vec3(across.x, 0.0, across.y) * (blocks.r * 0.5 + runs.r * 0.6)
				+ vec3(0.0, beds.g * 0.5 + blocks.g * 0.4 + joint * 0.25, 0.0)) * granite;
	}

	// White quartz beaches, wet at the waterline; dark boulders where steep.
	float low = 1.0 - smoothstep(4.0, 10.0, altitude + 3.0 * broad.b);
	float bright = smoothstep(0.17, 0.30, luma) * (1.0 - green);
	float dry = smoothstep(0.2, 1.8, altitude + 1.4 * grit);
	float sandy = low * bright * (1.0 - smoothstep(0.14, 0.4, steepness)) * (1.0 - streets);
	float ripple = p.x * 5.0 + p.y * 9.0 + broad.b * 17.0 + mid.b * 5.0;
	float dunes = sin(ripple) * (1.0 - smoothstep(1.0, 3.14, fwidth(ripple)));
	land = mix(land, mix(vec3(0.24, 0.195, 0.14), vec3(0.70, 0.62, 0.49), dry) * (1.0 + 0.06 * dunes), smoothstep(0.0, 0.6, sandy) * 0.94);
	float tide = (1.0 - smoothstep(0.3, 2.6, altitude + 2.0 * grit)) * (1.0 - sandy);
	land = mix(land, vec3(0.115, 0.105, 0.092) * (1.0 + mid.b), tide * 0.8);

	// Roofs and yards too small for the survey: break the pale blur of the
	// photograph into plots of clay tile, concrete slab and shaded lanes.
	float urban = (1.0 - forest) * (1.0 - 0.85 * lawn) * (1.0 - granite) * (1.0 - smoothstep(0.0, 0.5, sandy)) * (1.0 - tide) * (1.0 - survey.x);
	float tone = dot(land, vec3(0.3, 0.59, 0.11));
	vec2 plot = floor(p / vec2(9.0, 12.0) + 0.3 * mid.rg);
	vec2 lot = scatter(plot);
	vec3 roof = mix(vec3(0.215, 0.105, 0.062), vec3(0.20, 0.195, 0.18), step(0.52, lot.x));
	roof *= 0.62 + 0.75 * lot.y;
	float plots = urban * (1.0 - smoothstep(3.5, 14.0, pixel));
	vec3 quarter = mix(vec3(0.158, 0.142, 0.116), vec3(0.165, 0.166, 0.152), 0.5 + broad.g);
	land = mix(land, quarter * (0.62 + 2.4 * tone), urban * 0.72);
	// Where the houses themselves are drawn, leave paving, weeds and yards.
	float detailed = 1.0 - smoothstep(2300.0, 3600.0, length(VERTEX));
	plots *= 1.0 - 0.88 * detailed;
	land = mix(land, vec3(0.074, 0.092, 0.036), detailed * urban * (1.0 - streets) * 0.62 * smoothstep(-0.05, 0.22, mid.b + 0.6 * broad.r));
	land = mix(land, roof, plots * 0.55 * (1.0 - streets));
	land *= 1.0 + urban * (0.5 * fine.r + 0.35 * mid.r);

	land = mix(land, vec3(0.19, 0.20, 0.085), 0.92 * survey.x);
	float wet = wetness * streets;
	float natural = max(max(lawn, forest * 0.3), sandy * 0.3);
	float texture_gain = fine.b * (0.24 + 0.4 * natural) + close.b * (0.2 + 0.4 * natural) + grit * 0.18;
	ALBEDO = max(land, vec3(0.0)) * 0.78 * (1.0 + texture_gain * (1.0 - 0.6 * survey.x)) * (1.0 - 0.35 * wet);
	if (sun.y > 0.0) {
		ALBEDO *= cloud_light(world, sun, cloud_time);
	}

	// Relief in world space: domed crowns in the forest, sheets on the walls.
	float covered = forest * (1.0 - granite);
	vec3 bump = vec3(crowns.x, 0.0, crowns.y) * covered * crown_view * 0.95;
	bump += vec3(mid.r, 0.0, mid.g) * covered * 0.5;
	bump += vec3(fine.r + close.r, 0.0, fine.g + close.g) * 0.16 * (1.0 - granite);
	bump += scar;
	NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX) * bump);
	// Seeping stains shine; so does wet sand.
	ROUGHNESS = mix(mix(0.95, 0.45, tide * (1.0 - dry)), 0.22, wet);
	ROUGHNESS = mix(ROUGHNESS, 0.58, granite * stain * 0.8);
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
