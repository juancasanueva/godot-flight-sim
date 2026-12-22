shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;
#include "res://flight/cockpit/steady.gdshaderinc"
// Projected symbology: only the ink exists, there is no face behind it.
#include "res://flight/cockpit/viper_ink.gdshaderinc"
uniform float gain = 1.0;
uniform float daylight = 1.0; // Thicker ink against bright clouds.

void vertex() {
	HOLD_STEADY
}

void fragment() {
	vec4 light = ink(UV, dFdx(UV), dFdy(UV));
	ALBEDO = light.rgb / max(light.a, 0.001) * gain;
	ALPHA = mix(light.a, 1.0 - pow(1.0 - light.a, 2.4), daylight);
}
