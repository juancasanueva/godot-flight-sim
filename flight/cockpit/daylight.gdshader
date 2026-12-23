shader_type spatial;
render_mode specular_disabled;
// Five patches that show how bright the sky is above, left, right, ahead and behind the
// cockpit: a white card turned to each side, lit by the sky alone.
uniform mat3 frame; // Cockpit to world.

void fragment() {
	float side = floor(SCREEN_UV.x * 5.0);
	vec3 way = side < 1.0 ? vec3(0.0, 1.0, 0.0) : side < 2.0 ? vec3(-1.0, 0.0, 0.0) : side < 3.0 ? vec3(1.0, 0.0, 0.0)
		: side < 4.0 ? vec3(0.0, 0.0, -1.0) : vec3(0.0, 0.0, 1.0);
	NORMAL = normalize(mat3(VIEW_MATRIX) * (frame * way));
	ALBEDO = vec3(1.0);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
