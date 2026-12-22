shader_type spatial;
#include "res://scenery/terrain/pages.gdshaderinc"
uniform sampler2D south : filter_linear, repeat_disable;
uniform sampler2D north : filter_linear, repeat_disable;
uniform sampler2D wide : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D detail : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D micro : filter_linear_mipmap, repeat_enable;
uniform sampler2D field : repeat_enable, filter_linear;
uniform vec3 sun = vec3(0.0);
#include "res://sky/cover.gdshaderinc"
#include "res://sky/horizon.gdshaderinc"
#include "res://scenery/region/glow.gdshaderinc"
uniform float night = 0.0;
#include "res://scenery/lights/streets.gdshaderinc"
#include "res://scenery/sf/shore/edge.gdshaderinc"
const float SIDE = 38643.66;
varying vec2 world;
varying float altitude;

float height(vec2 p) {
	vec2 dem_uv = vec2(p.x, p.y * 512.0 / float(textureSize(south, 0).y));
	vec2 height_rg = textureLod(south,dem_uv,0.0).rg;
	if (p.y < 1.0/512.0) {
		height_rg = textureLod(north,vec2(p.x,1.0),0.0).rg;
	}
	return dot(height_rg,vec2(256.0,1.0))*255.0/16.0 - 16.0;
}
void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX,1.0)).xz;
	UV = (world - vec2(-11354.435,18998.727)) / vec2(38643.66,15457.464);
	VERTEX.y = height(UV);
	altitude = VERTEX.y;
	vec2 d = vec2(1.0/1280.0,1.0/512.0);
	NORMAL = normalize(vec3(height(UV-d.x*vec2(1,0))-height(UV+d.x*vec2(1,0)),60.38,
		height(UV-d.y*vec2(0,1))-height(UV+d.y*vec2(0,1))));
}
void fragment() {
	vec2 dem_uv = vec2(UV.x, UV.y * 512.0 / float(textureSize(south, 0).y));
	vec2 map = vec2(UV.x, UV.y * 0.4 + 1.0) * SIDE;
	vec2 at_edge = edge_field(map, SIDE, texture(south, dem_uv));
	if (at_edge.x > 0.0) {
		discard;
	}
	vec2 uv = (world - vec2(6035.21,18998.73))/5796.55;
	vec2 edge = min(uv, 1.0-uv);
	vec3 land = mix(texture(wide, UV).rgb, texture(detail,uv).rgb, smoothstep(0.0,0.024,min(edge.x,edge.y)));
	land = cached_photo(land, world);
	vec3 aerial = land;
	float graded = max(texture(south, dem_uv).b, smoothstep(1.0, 1.004, UV.y));
	land = mix(land, vec3(0.205, 0.192, 0.093), graded * 0.92);
	land = quay(land, aerial, micro, world, at_edge.x, sheltered(map, SIDE) * (1.0 - graded));
	float grit = texture(micro,world/105.0).b - 0.5;
	vec3 fine = close_grain(micro, vec3(world.x, altitude, world.y), grit);
	NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX) * vec3(fine.x, 0.0, fine.y) * 0.28);
	land *= 1.0 + fine.b * 0.33;
	ALBEDO = land * (0.71+0.11*grit);
	if (sun.y > 0.0) {
		ALBEDO *= cloud_light(vec3(world.x, altitude, world.y), sun, cloud_time);
	}
	if (night > 0.0) {
		EMISSION = street_light(world, regional_light(world) * (1.0 - graded));
	}
	ROUGHNESS = 0.9;
	still_water(world, smoothstep(-0.6, 0.6, at_edge.y), field, night, VIEW_MATRIX, VIEW, length(VERTEX),
			ALBEDO, NORMAL, EMISSION, ROUGHNESS);
	haze_land(distance(world, CAMERA_POSITION_WORLD.xz), ALBEDO, EMISSION, SPECULAR);
}
