shader_type spatial;

uniform sampler2D livery : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D wear : filter_linear_mipmap_anisotropic;
uniform sampler2D rivets : hint_normal, filter_linear_mipmap_anisotropic;
uniform int scheme = 0;
#include "res://flight/airframe/surfaces.gdshaderinc"
uniform sampler2D field : repeat_enable, filter_linear;
uniform vec3 sun = vec3(0.0);
#include "res://sky/cover.gdshaderinc"

varying float daylight;

void vertex() {
	deflect(VERTEX, NORMAL, TANGENT, BINORMAL);
	vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	daylight = 1.0;
	if (sun.y > 0.0 && world.y < 2900.0) {
		float shade = cloud_light(world, sun, cloud_time);
		daylight = mix(shade, 1.0, smoothstep(1800.0, 2900.0, world.y));
	}
}

#include "res://flight/airframe/repaint.gdshaderinc"

void fragment() {
	vec3 base = texture(livery,UV).rgb;
	float rough = texture(wear,UV).g;
	NORMAL_MAP = texture(rivets,UV).rgb;
	NORMAL_MAP_DEPTH = 0.78;
	vec2 p = (vec2(1.0-UV.y, UV.x)*2048.0 - vec2(65.0,1024.0)) / vec2(165.0,129.0);
	bool underside = UV.y >= 0.5 && p.y < -2.05 && p.x > 2.013;
	if (scheme > 0 && !underside) {
		base = repaint(base,p,UV.y < 0.5);
	}
	// Streak the rinsed pigment aft, leaving the original markings intact.
	float streak = 0.5 + 0.5*sin(p.x*91.0 + 1.8*sin(p.x*31.0) + p.y);
	streak *= 0.5 + 0.5*sin(19.0*p.x + 2.4*p.y);
	float soot = smoothstep(2.0,6.7,p.y) * streak;
	float scuff = smoothstep(0.39,0.68,rough);
	ALBEDO = base * (1.0 - 0.18*soot - 0.045*streak) * daylight;
	METALLIC = mix(0.17,0.32,scuff);
	ROUGHNESS = clamp(rough*1.03 + 0.08*streak,0.38,0.74);
	CLEARCOAT = 0.19*(1.0-scuff);
	CLEARCOAT_ROUGHNESS = 0.27;
}
