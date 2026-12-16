shader_type spatial;
render_mode unshaded, fog_disabled, depth_draw_never, cull_back;
uniform sampler2D field : repeat_enable, filter_linear;
uniform vec3 sun;

#include "res://sky/clouds.gdshaderinc"

void fragment() {
	vec3 d = mat3(INV_VIEW_MATRIX) * -VIEW;
	vec3 eye = CAMERA_POSITION_WORLD * 0.001 + vec3(TIME * 0.013, 0.0, 0.0);
	vec4 bank = clouds(mix(vec3(0.47,0.60,0.77), vec3(0.021,0.034,0.067),night),eye,d);
	ALBEDO = bank.rgb / max(bank.a,0.0001);
	ALPHA = bank.a;
}
