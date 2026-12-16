shader_type spatial;
render_mode unshaded, fog_disabled, depth_draw_never, cull_disabled;
uniform sampler2D screen : hint_screen_texture, filter_linear, repeat_disable;
uniform sampler2D field : filter_linear, repeat_enable;
uniform float thrust;

void fragment() {
	// Distort only the pixels behind the jet, not the whole chase view.
	float downstream = 1.0-UV.y;
	vec2 p = vec2(UV.x*13.0, downstream*22.0 - TIME*29.0);
	vec2 eddy = texture(field,p/256.0).rb - 0.5;
	eddy += 0.44*(texture(field,(p*2.7 + TIME*13.0)/256.0).rb - 0.5);
	float taper = smoothstep(0.0,0.12,downstream) * (1.0-smoothstep(0.18,1.0,downstream));
	taper *= smoothstep(0.01,0.42,abs(dot(NORMAL,VIEW)));
	vec2 displacement = eddy * vec2(0.0045,0.008) * thrust * taper;
	ALBEDO = texture(screen,SCREEN_UV + displacement).rgb;
	ALPHA = taper;
}
