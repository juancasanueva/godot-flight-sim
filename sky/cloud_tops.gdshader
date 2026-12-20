shader_type spatial;
render_mode unshaded, fog_disabled, depth_draw_never, cull_disabled;
uniform sampler2D field : repeat_enable, filter_linear;
uniform sampler2D depth : hint_depth_texture, repeat_disable, filter_nearest;
uniform vec3 sun;

#include "res://sky/clouds.gdshaderinc"

void vertex() {
	POSITION = vec4(VERTEX.xy,1.0,1.0);
}

void fragment() {
	vec3 eye = CAMERA_POSITION_WORLD * 0.001;
	if (eye.y <= 1.35) { discard; }
	// A plane at cloud base misses horizontal rays inside a bank. Integrate
	// up to the nearest opaque surface, skipping sky pixels handled separately.
	float z = textureLod(depth,SCREEN_UV,0.0).r;
	if (z <= 0.0) { discard; }
	vec4 hit = INV_PROJECTION_MATRIX * vec4(SCREEN_UV*2.0-1.0,z,1.0);
	vec3 d = mat3(INV_VIEW_MATRIX)*normalize(hit.xyz);
	float limit = min(32.0,0.001*length(hit.xyz)/max(hit.w,0.000001));
	vec3 haze = mix(vec3(0.47,0.60,0.77),vec3(0.021,0.034,0.067),night);
	if (storm > 0.9) {
		vec2 column = eye.xz + d.xz*10.0 + vec2(drift*0.013,0.0);
		haze = mix(haze,vec3(0.14,0.19,0.26)*(1.0-0.91*night),mix(0.25,1.0,front_strength(column)));
	}
	vec4 bank = clouds(haze,eye,d,limit);
	ALBEDO = bank.rgb / max(bank.a,0.0001);
	ALPHA = bank.a;
}
