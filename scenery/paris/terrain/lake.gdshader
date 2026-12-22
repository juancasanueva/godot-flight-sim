shader_type spatial;
// Sheltered lakes, basins and canals, draped on the terrain.

#include "res://sky/horizon.gdshaderinc"
uniform sampler2D field : repeat_enable, filter_linear_mipmap;
uniform float night = 0.0;
varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 drift = vec2(TIME * 0.0042, TIME * 0.0027);
	vec2 wave = texture(field, world.xz / 41.0 + drift).rb + texture(field, world.zx / 17.0 - drift * 1.9).rb - 1.0;
	float calm = 1.0 - smoothstep(300.0, 2600.0, length(VERTEX));
	NORMAL = normalize(mat3(VIEW_MATRIX) * vec3(wave.x * 0.10 * calm, 1.0, wave.y * 0.10 * calm));
	float depth = texture(field, world.xz / 330.0).b;
	ALBEDO = mix(vec3(0.011, 0.022, 0.015), vec3(0.026, 0.042, 0.023), depth);
	// Standing sky colour keeps small basins bright against dark gardens.
	float fresnel = 0.03 + 0.97 * pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 5.0);
	EMISSION = mix(vec3(0.19, 0.27, 0.36), vec3(0.006, 0.009, 0.018), night) * fresnel * 0.55;
	ROUGHNESS = 0.09;
	SPECULAR = 0.5;
	float ignored;
	haze_land(distance(world.xz, CAMERA_POSITION_WORLD.xz), ALBEDO, EMISSION, ignored);
}
