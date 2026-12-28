shader_type canvas_item;
// Sight goes from the edges inwards, and last of all in the middle.
uniform float dark = 0.0;
uniform float red = 0.0;

void fragment() {
	float away = length((UV - 0.5) * vec2(1.3, 1.0)) * 1.5;
	float rim = mix(1.5, -0.35, dark);
	float shade = smoothstep(rim - 0.55, rim + 0.25, away) * smoothstep(0.0, 0.12, dark);
	float flush_ = red * smoothstep(-0.1, 1.0, away + 0.5 * red) * 0.75;
	// A little noise keeps the dark from showing steps.
	shade = clamp(shade + (fract(sin(dot(FRAGCOORD.xy, vec2(12.9898, 78.233))) * 43758.5453) - 0.5) * 0.02 * step(0.001, shade), 0.0, 1.0);
	COLOR = vec4(vec3(0.42, 0.015, 0.01) * flush_ * (1.0 - shade), max(shade * 0.985, flush_));
}
