shader_type spatial;
render_mode unshaded, cull_disabled, depth_test_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// Writes how high the first thing is that an upright camera meets, metres over the hangar's origin.
uniform sampler2D depth : hint_depth_texture, repeat_disable, filter_nearest;
uniform bool up;

void vertex() {
	POSITION = vec4(VERTEX.xy * 2.0, 1.0, 1.0);
}

void fragment() {
	float found = texture(depth, SCREEN_UV).r; // 1 at the camera, 0 where nothing is.
	float away = (1.0 - found) * 8.0;
	// Stored so that empty is black: under, 8 at the floor; over, 8 at the ceiling.
	ALBEDO = vec3(found <= 0.0 ? 0.0 : 8.0 - away);
	ALPHA = 1.0;
}
