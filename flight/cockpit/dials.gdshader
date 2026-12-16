shader_type spatial;
render_mode unshaded, cull_disabled;
#include "res://flight/cockpit/shadow.gdshaderinc"

uniform sampler2D instruments : source_color, filter_linear, repeat_disable;

void fragment() {
	vec4 dial = texture(instruments, UV);
	// The backlight keeps the face readable under the frame's shadow.
	ALBEDO = dial.rgb * (1.0 - 0.35 * shadow(point));
	ALPHA = dial.a;
	ALPHA_SCISSOR_THRESHOLD = 0.4;
}
