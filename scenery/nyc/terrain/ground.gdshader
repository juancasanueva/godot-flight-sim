shader_type spatial;

uniform sampler2D relief : filter_linear, repeat_disable;
uniform sampler2D region : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D core_photo : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D micro : filter_linear_mipmap_anisotropic, repeat_enable;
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

void fragment() {
	vec2 dx = dFdx(UV) * 0.8;
	vec2 dy = dFdy(UV) * 0.8;
	vec3 aerial = textureGrad(region, UV, dx, dy).rgb;
	// z16 city inset inside the z14 mosaic, feathered over 90 m.
	vec2 inset = (UV * tile_span - core_origin) / core_size;
	vec2 edge = min(inset, 1.0 - inset) * core_size;
	float blend = smoothstep(0.0, 0.2, min(edge.x, edge.y));
	if (blend > 0.0) {
		vec2 ratio = tile_span / core_size;
		aerial = mix(aerial, textureGrad(core_photo, inset, dx * ratio, dy * ratio).rgb, blend);
	}

	vec3 grain = texture(micro, world.xz / 82.0).rgb - 0.5;
	float grass = smoothstep(0.008, 0.053, aerial.g - aerial.b);
	vec3 land = aerial * mix(vec3(1.0), vec3(1.08, 1.04, 0.86), grass);
	vec2 survey = texture(relief, UV).ba;
	land = mix(land, vec3(0.205, 0.192, 0.093), 0.92 * survey.x);
	float streets = survey.y * (1.0 - survey.x);
	float wet = wetness * streets;
	ALBEDO = land * 0.72 * (1.0 + grain.b * (0.12 + 0.42 * grass)) * (1.0 - 0.35 * wet);
	if (sun.y > 0.0) {
		ALBEDO *= cloud_light(world, sun, cloud_time);
	}
	NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX) * vec3(grain.x, 0.0, grain.y) * 0.2);
	ROUGHNESS = mix(0.94, 0.22, wet);
	EMISSION = vec3(1.0, 0.58, 0.24) * night * streets * (0.17 + wet * 0.18);
	haze_land(distance(world.xz, CAMERA_POSITION_WORLD.xz), ALBEDO, EMISSION, SPECULAR);
}
