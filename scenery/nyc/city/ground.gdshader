shader_type spatial;
// Aerial imagery sharpened with lawns, asphalt, paving and sand. The harbour
// is cut out along its mapped edge; bulkheads and piers close the step.

uniform sampler2D relief : filter_linear, repeat_disable;
uniform sampler2D region : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D core_photo : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D micro : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D banks : filter_linear, repeat_disable;
uniform sampler2D cover : filter_nearest, repeat_disable;
uniform sampler2D field : repeat_enable, filter_linear;
uniform vec3 sun = vec3(0.0);
uniform float night = 0.0;
uniform float wetness = 0.0;
uniform vec2 origin;
uniform vec2 span;
uniform vec2 core_origin;
uniform vec2 core_size;
uniform vec2 tile_span;
#include "res://sky/cover.gdshaderinc"
#include "res://sky/horizon.gdshaderinc"

varying vec3 world;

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
}

// Share of park and wood around a point, blended across the survey's sites.
vec2 planted(vec2 uv) {
	vec2 at = uv * vec2(textureSize(cover, 0)) - 0.5;
	ivec2 cell = ivec2(floor(at));
	vec2 f = fract(at);
	vec4 kind = vec4(texelFetch(cover, cell, 0).r, texelFetch(cover, cell + ivec2(1, 0), 0).r,
			texelFetch(cover, cell + ivec2(0, 1), 0).r, texelFetch(cover, cell + ivec2(1, 1), 0).r) * 255.0;
	vec4 weight = vec4((1.0 - f.x) * (1.0 - f.y), f.x * (1.0 - f.y), (1.0 - f.x) * f.y, f.x * f.y);
	return vec2(dot(weight, 1.0 - step(0.5, abs(kind - 1.0))), dot(weight, 1.0 - step(0.5, abs(kind - 2.0))));
}

vec3 grain(vec2 p) {
	return texture(micro, p).rgb - 0.5;
}

void fragment() {
	vec2 survey = texture(relief, UV).ba;
	// Graded airfields stand on fill that the shoreline does not always show.
	if (texture(banks, UV).r > 0.5039 && survey.x < 0.5) {
		discard;
	}
	vec2 dx = dFdx(UV) * 0.75;
	vec2 dy = dFdy(UV) * 0.75;
	vec3 aerial = textureGrad(region, UV, dx, dy).rgb;
	vec2 inset = (UV * tile_span - core_origin) / core_size;
	vec2 edge = min(inset, 1.0 - inset) * core_size;
	float blend = smoothstep(0.0, 0.2, min(edge.x, edge.y));
	if (blend > 0.0) {
		vec2 ratio = tile_span / core_size;
		aerial = mix(aerial, textureGrad(core_photo, inset, dx * ratio, dy * ratio).rgb, blend);
	}
	// Sharpen the regional photograph's own blocks and yards.
	vec3 blur = textureLod(region, UV, 5.0).rgb;
	aerial = max(aerial + (aerial - blur) * 0.75, aerial * 0.4);
	vec2 p = world.xz;
	float pixel = max(length(dFdx(p)), length(dFdy(p)));
	// White roofs were clipped by the camera: bring them down.
	float bright = dot(aerial, vec3(0.3, 0.59, 0.11));
	aerial *= mix(1.0, 0.34 / max(bright, 0.34), smoothstep(0.22, 0.60, bright));
	float luma = dot(aerial, vec3(0.3, 0.59, 0.11));
	vec3 broad = grain(p / 310.0);
	vec3 mid = grain(p.yx / 71.0);
	vec3 fine = grain(p / 15.0);
	vec3 close = grain(p.yx / 3.3);
	float near = 1.0 - smoothstep(0.6, 3.0, pixel);

	vec3 land = mix(vec3(luma), aerial, 0.92);
	float murk = 1.0 - smoothstep(0.02, 0.09, luma);
	land = mix(land, vec3(0.074, 0.076, 0.066), 0.66 * murk);
	float green = smoothstep(0.004, 0.034, aerial.g - max(aerial.b * 1.05, aerial.r * 0.975));
	float graded = survey.x;
	float streets = survey.y * (1.0 - graded);
	vec2 plants = planted(UV) * (1.0 - graded);
	green = max(green, max(plants.x * 0.75, plants.y) * (1.0 - smoothstep(0.24, 0.40, luma)));

	float shade = 1.0 - smoothstep(0.035, 0.11, luma);
	vec3 lawn = mix(vec3(0.066, 0.108, 0.028), vec3(0.136, 0.172, 0.050), clamp(0.5 + broad.b + 0.8 * mid.g + 2.0 * (luma - 0.12), 0.0, 1.0));
	lawn = mix(lawn, vec3(0.070, 0.098, 0.031), 0.75 * shade);
	lawn *= 1.0 + near * (0.55 * fine.b + 0.6 * close.b) + 0.3 * mid.b;
	land = mix(land, mix(land * 0.85, lawn, 0.76), green);

	// Sidewalk flags, tar and gravel in place of blurred roofs; sand where the
	// photograph is pale and warm.
	float hard = 1.0 - green;
	float pale = smoothstep(0.16, 0.40, luma);
	float warm = smoothstep(0.05, 0.13, aerial.r - aerial.b) * smoothstep(0.22, 0.36, luma);
	vec3 tar = mix(vec3(0.092, 0.092, 0.094), vec3(0.150, 0.146, 0.138), 0.5 + 0.8 * mid.r + 0.6 * fine.g);
	vec3 flags = mix(vec3(0.235, 0.230, 0.216), vec3(0.330, 0.322, 0.300), 0.5 + mid.b);
	vec2 joint = abs(fract(p / 1.52) - 0.5);
	flags *= 1.0 - 0.24 * smoothstep(0.45, 0.5, max(joint.x, joint.y)) * (1.0 - smoothstep(0.03, 0.20, pixel));
	vec3 sand = mix(vec3(0.36, 0.315, 0.235), vec3(0.47, 0.42, 0.33), 0.5 + mid.g + broad.r);
	float detailed = 1.0 - smoothstep(2200.0, 3500.0, length(VERTEX));
	vec3 paving = mix(mix(tar, flags, pale), sand, warm) * (0.86 + 1.1 * luma);
	land = mix(land, paving, hard * detailed * 0.55);
	land *= 1.0 + hard * near * (0.28 * fine.b + 0.24 * close.b);

	// From a distance the outer blocks are roofs in every shade of brown.
	land *= mix(vec3(1.0), vec3(0.66, 0.62, 0.58) + 0.5 * broad.b + 0.4 * mid.r, hard * pale * (1.0 - 0.45 * detailed) * (1.0 - warm));

	// Undergrowth and leaf litter beneath the trees; closed crowns far away.
	vec3 floor_near = mix(vec3(0.120, 0.106, 0.058), vec3(0.078, 0.110, 0.034), clamp(0.55 + 1.6 * mid.g + fine.r, 0.0, 1.0));
	floor_near *= 1.0 + near * (0.5 * fine.b + 0.5 * close.b);
	vec3 crowns = mix(vec3(0.034, 0.050, 0.018), vec3(0.078, 0.092, 0.034), clamp(0.5 + 1.8 * fine.g + 0.9 * mid.b + 0.5 * broad.r, 0.0, 1.0));
	land = mix(land, mix(crowns, floor_near, detailed), 0.85 * plants.y);

	// Mown airfield grass.
	vec3 field_grass = vec3(0.150, 0.145, 0.068) * (1.0 + 0.5 * mid.b + near * 0.5 * fine.b);
	land = mix(land, field_grass, 0.92 * graded);
	float wet = wetness * streets;
	ALBEDO = max(land, vec3(0.0)) * 0.80 * (1.0 - 0.35 * wet);
	if (sun.y > 0.0) {
		ALBEDO *= cloud_light(world, sun, cloud_time);
	}
	NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX) * vec3(fine.x + close.x, 0.0, fine.y + close.y) * 0.16);
	ROUGHNESS = mix(0.94, 0.22, wet);
	EMISSION = vec3(1.0, 0.64, 0.32) * night * streets * (0.17 + wet * 0.18);
	haze_land(distance(world.xz, CAMERA_POSITION_WORLD.xz), ALBEDO, EMISSION, SPECULAR);
}
