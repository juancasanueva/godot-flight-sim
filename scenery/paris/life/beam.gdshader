shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, cull_disabled;
// Searchlight cone seen through the haze: brightest near the lamp and where
// the line of sight runs along the beam.

uniform float strength = 0.0;

void fragment() {
	float edge = abs(dot(normalize(NORMAL), normalize(VIEW)));
	float fall = pow(1.0 - UV.x, 3.2);
	ALBEDO = vec3(1.0, 0.95, 0.82) * strength * fall * pow(edge, 2.4) * 0.055;
}
