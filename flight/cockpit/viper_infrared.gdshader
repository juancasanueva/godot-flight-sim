shader_type canvas_item;
render_mode unshaded;
// Infrared picture: warm things white, with sensor grain. `lost` leaves only the grain.
uniform float lost = 0.0;
uniform float clock = 0.0;
uniform float level = 1.0; // Brightness; `modulate` does not reach this shader.

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(41.31, 289.17)) + clock * 17.0) * 43758.5453);
}

void fragment() {
	vec3 seen = texture(TEXTURE, UV).rgb;
	float heat = dot(seen, vec3(0.42, 0.40, 0.18)) + 0.35 * max(0.0, seen.r - seen.b);
	heat = smoothstep(0.02, 0.85, heat);
	heat += (hash(floor(UV * 224.0)) - 0.5) * 0.07;
	heat *= 1.0 - 0.35 * dot(UV - 0.5, UV - 0.5) * 2.0;
	float snow = hash(floor(UV * 128.0)) * (0.55 + 0.45 * step(0.5, hash(vec2(floor(UV.y * 40.0), 1.0))));
	COLOR = vec4(vec3(0.86, 1.0, 0.92) * mix(heat * 0.8, snow * 0.6, lost) * level, 1.0);
}
