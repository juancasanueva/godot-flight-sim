shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;

void fragment() {
	float width = abs(UV.x*2.0-1.0);
	float core = exp(-8.0*width*width);
	float fringe = 1.0-smoothstep(0.0,1.0,width);
	ALBEDO = COLOR.rgb;
	ALPHA = COLOR.a * mix(core,fringe,UV.y);
}
