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
	// up to the nearest opaque surface, or through the bank on sky rays.
	float z = textureLod(depth,SCREEN_UV,0.0).r;
	vec4 hit = INV_PROJECTION_MATRIX * vec4(SCREEN_UV*2.0-1.0,z,1.0);
	vec3 d = mat3(INV_VIEW_MATRIX)*normalize(hit.xyz);
	float weight = z <= 0.0 ? 1.0-sky_cloud_weight(eye.y,d.y) : 1.0;
	if (weight <= 0.0) { discard; }
	// From high up the banks go on farther and end in the haze, not at an edge.
	float reach = mix(32.0,58.0,aloft);
	float limit = min(reach,0.001*length(hit.xyz)/max(hit.w,0.000001));
	weight *= 1.0 - aloft*smoothstep(0.45,1.0,(eye.y-2.9)/max(-d.y,0.001)/reach);
	vec4 bank = clouds(distance_haze,eye,d,limit);
	ALBEDO = bank.rgb / max(bank.a,0.0001);
	ALPHA = bank.a * weight;
}
