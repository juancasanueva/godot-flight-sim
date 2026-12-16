shader_type spatial;
render_mode ambient_light_disabled, cull_disabled, specular_disabled;

uniform sampler2D field : repeat_enable, filter_linear_mipmap;
uniform vec3 sun;
varying vec3 world;
#include "res://sky/cover.gdshaderinc"

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX,1.0)).xyz;
}

vec2 ripple(vec2 p) {
	return texture(field, p).rb - 0.5;
}

void fragment() {
	vec3 view = normalize(CAMERA_POSITION_WORLD - world);
	vec2 p = world.xz;
	vec2 wind = vec2(TIME*0.009, TIME*0.003);
	vec2 slope = ripple(p/vec2(730.0,1600.0) + wind) * 0.20;
	slope += ripple(p/vec2(200.0,420.0) - wind*1.6)*0.29;
	slope += ripple(p/vec2(55.0,96.0) + wind*3.0)*0.36;
	slope += ripple(p/vec2(3800.0,5900.0) + wind*0.25)*0.063;
	vec3 n = normalize(vec3(slope.x,1.0,slope.y));
	vec3 r = reflect(-view,n);
	float fresnel = 0.02 + 0.98*pow(1.0-clamp(dot(view,n),0.0,1.0),5.0);
	float facing = max(dot(r,sun),0.0);
	vec3 sky = mix(vec3(0.55,0.72,0.9),vec3(0.09,0.29,0.58),smoothstep(0.0,0.55,r.y));
	float shallows = texture(field,p/58000.0).b;
	vec3 water = mix(vec3(0.006,0.045,0.077),vec3(0.03,0.17,0.19),shallows);
	float dusk = 1.0-smoothstep(0.08,0.32,sun.y);
	vec3 light = mix(vec3(1.0,0.95,0.86),vec3(1.0,0.46,0.16),dusk);
	sky = mix(sky, vec3(0.79,0.37,0.23),dusk*pow(facing,4.0));
	water *= 0.78+0.52*texture(field, p/179000.0+wind*0.02).b;
	ALBEDO = mix(water,sky,fresnel) + light*(pow(facing,3400.0)*5.0 + pow(facing,170.0)*0.37 + pow(facing,12.0)*fresnel);
	ALBEDO *= cloud_light(world, sun, TIME);
}

void light() {
	DIFFUSE_LIGHT += ALBEDO * (0.32 + 0.68 * ATTENUATION);
}
