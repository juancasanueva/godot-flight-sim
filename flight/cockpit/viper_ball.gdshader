shader_type spatial;
render_mode unshaded, cull_disabled;
#include "res://flight/cockpit/steady.gdshaderinc"
#include "res://flight/cockpit/ball.gdshaderinc"
uniform float brightness = 1.0;
uniform float daylight = 1.0;

void vertex() {
	HOLD_STEADY
}

void fragment() {
	vec2 p = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y * 2.0);
	float r = length(p);
	vec3 color = ball(p);
	color *= brightness;
	// Curved glass over the whole case.
	float gloss = smoothstep(0.35, 0.95, dot(normalize(vec3(p, 0.9)), normalize(vec3(-0.45, 0.75, 0.55))));
	color += vec3(0.32, 0.40, 0.48) * pow(gloss, 5.0) * 0.16 * daylight;
	ALBEDO = color;
	if (r > 0.995) {
		discard;
	}
}
