shader_type canvas_item;
render_mode unshaded;

uniform sampler2D scene : hint_screen_texture, filter_nearest, repeat_disable;

void fragment() {
	vec3 light = textureLod(scene, SCREEN_UV, 0.0).rgb;
	float luma = dot(light, vec3(0.26, 0.63, 0.11));
	// Lift low-contrast terrain without clipping the luminous dial faces.
	float gain = 1.23 * luma / (0.23 + luma);
	vec2 tube = (SCREEN_UV - 0.5) * vec2(1.6, 1.8);
	float falloff = 1.0 - 0.70 * smoothstep(0.48, 1.24, length(tube));
	float grain = fract(52.982 * fract(dot(FRAGCOORD.xy, vec2(0.06711, 0.00584)) + TIME * 9.0));
	float signal = (0.043 + gain + (grain - 0.5) * 0.052) * falloff;
	vec3 phosphor = mix(vec3(0.23, 1.0, 0.40), vec3(0.77, 1.0, 0.82), pow(gain, 5.0));
	COLOR = vec4(signal * phosphor, 1.0);
}
