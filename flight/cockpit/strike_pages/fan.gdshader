shader_type canvas_item;
// Bends the painted beams of sector.gd into the fan of the ground radar.
uniform sampler2D echoes : filter_linear, repeat_disable;
uniform vec2 apex = vec2(256.0, 456.0);
uniform float radius = 400.0;
uniform float beam = 0.5;
const float SCAN = 1.0471976;

void fragment() {
	vec2 at = UV * 512.0 - apex;
	float away = length(at) / radius;
	float bearing = atan(at.x, -at.y) / SCAN * 0.5 + 0.5;
	float inside = step(away, 1.0) * step(0.0, bearing) * step(bearing, 1.0);
	float light = texture(echoes, vec2(bearing, away)).r;
	light = smoothstep(0.08, 0.85, light) * 0.9;
	float glow = 0.35 * smoothstep(0.012, 0.0, abs(bearing - beam));
	COLOR = vec4(vec3(0.36, 1.0, 0.52) * (light + glow), inside);
}
