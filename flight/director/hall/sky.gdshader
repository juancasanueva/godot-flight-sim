shader_type sky;
// Not seen itself: this is the hall as it lights the aircraft and shows in its skin.
uniform sampler2D views : filter_linear_mipmap, repeat_enable;
uniform mat4 shine;
uniform sampler2D covered : filter_linear, repeat_disable, hint_default_white;
uniform float cover = 36.0;
uniform float share = 0.4; // What the key light brings of the lamps' light.

void sky() {
	vec2 at = vec2(0.5 + atan(EYEDIR.x, -EYEDIR.z) / TAU, acos(clamp(EYEDIR.y, -1.0, 1.0)) / PI);
	vec4 parts = textureLod(views, at, AT_CUBEMAP_PASS ? 1.0 : 0.0);
	if (EYEDIR.y < -0.02) {
		// The aircraft stands in its own shadow, and its belly over it.
		vec2 on = EYEDIR.xz * 2.4 / -EYEDIR.y / cover + 0.5;
		parts *= mix(texture(covered, clamp(on, 0.0, 1.0)), vec4(1.0), smoothstep(0.4, 0.5, max(abs(on.x - 0.5), abs(on.y - 0.5))));
	} else {
		parts.r *= 1.0 - share * smoothstep(0.0, 0.25, EYEDIR.y);
	}
	COLOR = (shine * parts).rgb;
}
