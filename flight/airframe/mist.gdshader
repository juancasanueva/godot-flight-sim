shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;
uniform float strength;
uniform vec3 tint : source_color;

void fragment() {
	float t = UV.y;
	float center = 0.33 + 0.33*t + 0.027*sin(17.0*t - TIME*7.0);
	float width = (UV.x-center)/(0.14+0.38*t);
	float wisps = sin(UV.x*33.0 + sin(UV.x*79.0 + t*8.0 - TIME*11.0) + t*6.0);
	float fade = smoothstep(0.0,0.28,t) * (1.0-smoothstep(0.31,1.0,t));
	fade *= smoothstep(0.0,0.2,UV.x) * (1.0-smoothstep(0.72,1.0,UV.x));
	ALBEDO = tint;
	ALPHA = (0.44 + 0.09*wisps) * strength * exp(-2.2*width*width) * fade;
}
