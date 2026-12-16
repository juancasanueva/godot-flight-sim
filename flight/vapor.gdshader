shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;

void fragment() {
	float width = abs(UV.x*2.0-1.0);
	float core = exp(-8.0*width*width);
	float fringe = 1.0-smoothstep(0.0,1.0,width);
	ALBEDO = COLOR.rgb;
	float thread = exp(-48.0*pow(abs(width-0.42),2.0));
	float ripple = sin(UV.y*57.0 - TIME*6.1 + width*4.0);
	ALPHA = COLOR.a * (mix(core,fringe,UV.y) + 0.26*thread) * (0.84 + 0.16*ripple);
}
