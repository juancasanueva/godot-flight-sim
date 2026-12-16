shader_type spatial;
render_mode unshaded;
void vertex() {
	float range_m = length((MODELVIEW_MATRIX * vec4(VERTEX,1.0)).xyz);
	VERTEX *= clamp(range_m*0.0017,0.65,5.0);
}
void fragment() {
	ALBEDO = COLOR.rgb * 5.2;
}
