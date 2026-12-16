shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled;

uniform vec3 tint : source_color;
void vertex() {
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1],
		INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
}

void fragment() {
	vec2 p = UV - 0.5;
	float r2 = dot(p,p);
	ALBEDO = tint * (0.32*exp(-20.0*r2) + 1.8*exp(-130.0*r2) + 8.0*exp(-900.0*r2));
	ALPHA = 1.0-smoothstep(0.16,0.25,r2);
}
