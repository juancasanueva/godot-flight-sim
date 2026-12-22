shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, cull_disabled;
// The Eiffel Tower's flash bulbs. Each quad faces the camera and never gets
// smaller than a pixel, so the glitter still carries across the city.

uniform float seconds = 0.0;
uniform float strength = 0.0;
varying float flash;

void vertex() {
	float seed = INSTANCE_CUSTOM.x;
	float beat = floor(seconds * 4.0 + seed * 17.0);
	float roll = fract(sin(beat * 12.9898 + seed * 78.233) * 43758.5453);
	flash = step(0.86, roll) * (1.0 - fract(seconds * 4.0 + seed * 17.0)) * strength;
	vec4 center = VIEW_MATRIX * MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0);
	float size = max(0.55, -center.z * 0.0011) * step(0.01, flash);
	POSITION = PROJECTION_MATRIX * (center + vec4(VERTEX.xy * size, 0.0, 0.0));
}

void fragment() {
	float r = length(UV - 0.5) * 2.0;
	ALBEDO = vec3(1.0, 0.97, 0.88) * flash * pow(max(0.0, 1.0 - r), 2.0) * 7.0;
}
