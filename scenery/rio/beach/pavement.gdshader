shader_type spatial;
render_mode cull_disabled;
// The black and white stone mosaics: waves in Copacabana, blocks in Ipanema.
// UV runs across and along the walk in metres.
#include "res://sky/horizon.gdshaderinc"

uniform int pattern = 0;
uniform float night = 0.0;

void fragment() {
	vec2 p = UV;
	float pixel = max(fwidth(p.x), fwidth(p.y));
	float shade;
	if (pattern == 0) {
		float wave = p.x + 0.95 * sin(p.y * 6.28318 / 7.6);
		float band = abs(fract(wave / 2.5) - 0.5) * 2.0;
		shade = smoothstep(0.5 - pixel, 0.5 + pixel, band);
	} else {
		vec2 cell = abs(fract(p / vec2(3.25, 4.4)) - 0.5) * 2.0;
		float block = max(cell.x, cell.y);
		float ring = step(length(cell), 0.45);
		shade = abs(smoothstep(0.62 - pixel, 0.62 + pixel, block) - ring);
	}
	shade = mix(shade, 0.5, smoothstep(0.5, 2.4, pixel));
	float stone = fract(sin(dot(floor(p * 14.0), vec2(12.9898, 78.233))) * 43758.5453) - 0.5;
	float grain = 1.0 + 0.24 * stone * (1.0 - smoothstep(0.01, 0.06, pixel));
	ALBEDO = mix(vec3(0.045, 0.047, 0.05), vec3(0.56, 0.54, 0.49), shade) * grain;
	ROUGHNESS = 0.82;
	// Lamps along the avenue.
	float lamp = exp(-pow((mod(p.y, 38.0) - 19.0) / 9.0, 2.0));
	EMISSION = ALBEDO * vec3(1.0, 0.72, 0.42) * night * (0.16 + 0.9 * lamp);
	vec3 offset = mat3(INV_VIEW_MATRIX) * VERTEX;
	haze_land(length(offset.xz), ALBEDO, EMISSION, SPECULAR);
}
