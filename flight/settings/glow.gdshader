shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled;
// Light over a part in use, strongest at its outline.
uniform vec4 tint : source_color;

void fragment() {
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 1.6);
	ALBEDO = tint.rgb * (.22 + .9 * rim);
}
