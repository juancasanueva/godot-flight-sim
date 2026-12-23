shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled;
// Seen from the sun: how far each place stands toward it from the middle of the sheet.
// craft.gd holds the camera two metres from there.
varying float height;

void vertex() {
	height = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).z + 2.0;
}

void fragment() {
	ALBEDO = vec3(max(height, 0.0), 1.0, max(-height, 0.0));
}
