shader_type spatial;
uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
uniform float spacing;
uniform float origin;
uniform float outer;
uniform bool night = false;
varying vec2 apron;

void vertex() {
	apron = VERTEX.xz + vec2(origin, 39.0);
}

// A painted guide remains thin at a distance rather than growing with the pixel.
float line(float d, float width, float footprint) {
	return (1.0 - smoothstep(width, width + footprint, abs(d))) * width / (footprint + width);
}

void fragment() {
	vec2 m = apron;
	vec2 footprint = max(fwidth(m), vec2(0.015));
	vec2 slab = floor(m / 5.0);
	float grit = texture(grain, m / 53.0).b - 0.5;
	float shade = fract(sin(dot(slab, vec2(71.3, 43.1))) * 4773.7);
	vec2 joint = mod(m + 2.5, 5.0) - 2.5;
	float seams = max(line(joint.x, 0.026, footprint.x), line(joint.y, 0.026, footprint.y));
	vec3 ground = vec3(0.34, 0.329, 0.31) + shade * 0.035 - seams * 0.17;
	vec3 white = vec3(0.92, 0.93, 0.91);
	if (m.y < outer + 2.2) {
		ground = vec3(0.105, 0.116, 0.13);
		float edge = min(abs(m.y - 1.8), abs(m.y - outer - 2.0));
		float stripe = line(edge, 0.14, footprint.y);
		if (mod(m.x, 7.0) < 3.5) {
			stripe = max(stripe, line(m.y - (outer + 4.0) * 0.5, 0.12, footprint.y));
		}
		ground = mix(ground, white, stripe);
	} else {
		float x = mod(m.x - 5.2, spacing) - spacing * 0.5;
		float y = m.y - 40.0;
		float rubber = exp(-0.15 * pow(abs(abs(x) - 3.2), 2.0)) * smoothstep(-8.0, 4.0, y);
		ground *= 1.0 - 0.18 * rubber;
		float guide = line(y - 30.0, 0.2, footprint.y);
		if (y > -14.0 && y < 30.0) { guide = max(guide, line(x, 0.16, footprint.x)); }
		if (abs(x) < 1.2 && y > -15.0 && y < -9.0) {
			guide = max(guide, line(mod(y + 1.0, 2.0) - 1.0, 0.14, footprint.y));
		}
		ground = mix(ground, vec3(0.98, 0.59, 0.035), guide);
		if (abs(y) < 19.5) {
			ground = mix(ground, white, line(abs(x) - 19.4, 0.15, footprint.x));
		}
		ground = mix(ground, vec3(0.74, 0.07, 0.025), line(y + 20.0, 0.2, footprint.y));
	}
	ALBEDO = ground + grit * 0.11;
	ROUGHNESS = 0.84;
	if (night) {
		// Local pools of light beneath the fixed jetways without per-gate lights.
		vec2 delta = vec2(mod(m.x, spacing) - spacing * 0.5, m.y - 24.0);
		EMISSION = ALBEDO * vec3(0.68, 0.53, 0.35) * exp(-dot(delta, delta) * 0.003);
	}
}
