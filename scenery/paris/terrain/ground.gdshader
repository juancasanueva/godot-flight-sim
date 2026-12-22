shader_type spatial;
// Aerial imagery sharpened with lawns, sanded walks and paving. The Seine is
// cut out along its mapped banks; the quay walls close the step.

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
	if (texture(banks, UV).r > 0.5039) {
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
	// Pale paving and flat roofs were clipped by the camera: bring them down.
	float bright = dot(aerial, vec3(0.3, 0.59, 0.11));
	aerial *= mix(1.0, 0.44 / max(bright, 0.44), smoothstep(0.30, 0.62, bright));
	vec2 p = world.xz;
	float pixel = max(length(dFdx(p)), length(dFdy(p)));
	float luma = dot(aerial, vec3(0.3, 0.59, 0.11));
	vec3 broad = grain(p / 310.0);
	vec3 mid = grain(p.yx / 71.0);
	vec3 fine = grain(p / 15.0);
	vec3 close = grain(p.yx / 3.3);
	float near = 1.0 - smoothstep(0.6, 3.0, pixel);

	// The survey was flown in haze: restore contrast and drop the blue cast.
	vec3 land = mix(vec3(luma), aerial, 1.08) * vec3(1.06, 1.05, 1.0);
	// Open the shadows the photograph holds under trees and beside walls.
	float murk = 1.0 - smoothstep(0.02, 0.10, luma);
	land = mix(land, vec3(0.078, 0.080, 0.066), 0.72 * murk);
	float green = smoothstep(0.002, 0.030, aerial.g - max(aerial.b * 1.04, aerial.r * 0.965));
	float streets = texture(relief, UV).a;
	vec2 plants = planted(UV);
	green = max(green, max(plants.x * 0.75, plants.y) * (1.0 - smoothstep(0.24, 0.40, luma)));

	// Shade under planted crowns, then mown lawn where the photo is bright.
	float shade = 1.0 - smoothstep(0.035, 0.11, luma);
	vec3 lawn = mix(vec3(0.070, 0.116, 0.028), vec3(0.132, 0.178, 0.048), clamp(0.5 + broad.b + 0.8 * mid.g + 2.0 * (luma - 0.12), 0.0, 1.0));
	lawn = mix(lawn, vec3(0.076, 0.104, 0.032), 0.75 * shade);
	lawn *= 1.0 + near * (0.55 * fine.b + 0.6 * close.b) + 0.3 * mid.b;
	land = mix(land, mix(land * 0.8, lawn, 0.78), green);

	// Sanded garden walks, setts and worn asphalt in place of blurred roofs.
	float hard = 1.0 - green;
	float pale = smoothstep(0.20, 0.42, luma);
	vec3 sand = mix(vec3(0.335, 0.285, 0.205), vec3(0.47, 0.415, 0.32), 0.5 + mid.b + broad.g);
	vec3 setts = mix(vec3(0.115, 0.110, 0.100), vec3(0.205, 0.190, 0.165), 0.5 + 0.8 * mid.r);
	vec2 stone = p / vec2(0.62, 0.41);
	stone.x += 0.5 * mod(floor(stone.y), 2.0);
	vec2 joint = abs(fract(stone) - 0.5);
	setts *= 1.0 - 0.34 * smoothstep(0.38, 0.5, max(joint.x, joint.y)) * (1.0 - smoothstep(0.03, 0.22, pixel));
	float detailed = 1.0 - smoothstep(2200.0, 3500.0, length(VERTEX));
	vec3 paving = mix(setts, sand, pale) * (0.86 + 1.1 * luma);
	land = mix(land, paving, hard * detailed * 0.62);
	land *= 1.0 + hard * near * (0.28 * fine.b + 0.24 * close.b);

	// Undergrowth and leaf litter beneath the trees; closed crowns far away.
	vec3 floor_near = mix(vec3(0.128, 0.114, 0.060), vec3(0.082, 0.118, 0.034), clamp(0.55 + 1.6 * mid.g + fine.r, 0.0, 1.0));
	floor_near *= 1.0 + near * (0.5 * fine.b + 0.5 * close.b);
	vec3 crowns = mix(vec3(0.034, 0.052, 0.017), vec3(0.074, 0.096, 0.032), clamp(0.5 + 1.8 * fine.g + 0.9 * mid.b + 0.5 * broad.r, 0.0, 1.0));
	land = mix(land, mix(crowns, floor_near, detailed), 0.88 * plants.y);
	float wet = wetness * streets;
	ALBEDO = max(land, vec3(0.0)) * 0.90 * (1.0 - 0.35 * wet);
	if (sun.y > 0.0) {
		ALBEDO *= cloud_light(world, sun, cloud_time);
	}
	NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX) * vec3(fine.x + close.x, 0.0, fine.y + close.y) * 0.16);
	ROUGHNESS = mix(0.94, 0.22, wet);
	EMISSION = vec3(1.0, 0.60, 0.26) * night * streets * (0.20 + wet * 0.18);
	haze_land(distance(world.xz, CAMERA_POSITION_WORLD.xz), ALBEDO, EMISSION, SPECULAR);
}
