shader_type spatial;
// Sealed concrete with saw cuts, paint, tyre marks and oil, under baked light and the shadow of the aircraft.
#include "light.gdshaderinc"

uniform sampler2D colours : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D reliefs : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D sheet : filter_linear_mipmap, repeat_disable;
uniform sampler2D covered : filter_linear, repeat_disable, hint_default_white; // What the aircraft leaves of each part, from contact.gd.
uniform float cover = 36.0; // Width of that sheet, metres.
uniform float share = 0.4; // Of the lamps' light, what the shadows of the key light may take away.
uniform float keyed = 1.0; // 0 when the key light is the sun itself.
uniform vec4 crawler; // The tractor: middle and half sizes.

varying vec3 place;
varying vec3 shadowed; // Light that waits for the key light's shadow.

const float SLAB = 5.6;

float line(float d, float wide) { // A stripe of paint or a cut, as wide as told but never thinner than a pixel.
	float soft = max(fwidth(d), 0.0005);
	return (1.0 - smoothstep(wide - soft * 0.5, wide + soft * 0.5, abs(d))) * min(1.0, 2.0 * wide / soft);
}

void vertex() {
	place = VERTEX;
}

void fragment() {
	vec2 p = place.xz;
	// Two looks at the same scan hide where it repeats.
	vec2 other = mat2(vec2(0.79, 0.61), vec2(-0.61, 0.79)) * p / 4.7 + 0.37;
	float which = smoothstep(0.35, 0.65, clouds(p * 0.45) * 0.7 + clouds(p * 1.9) * 0.3);
	vec3 scan = mix(texture(colours, p / 3.1).rgb, texture(colours, other).rgb, which);
	vec3 relief = mix(texture(reliefs, p / 3.1).rgb, texture(reliefs, other).rgb, which);
	float broad = clouds(p * 0.21 + 7.0) * 0.6 + clouds(p * 0.83) * 0.4;
	float fine = clouds(p * 23.0) * 0.5 + clouds(p * 61.0) * 0.5;
	vec2 slab = floor(vec2(p.x / SLAB, (p.y + 21.6) / SLAB));
	vec3 colour = scan * vec3(1.62, 1.68, 1.72) * (0.72 + 0.36 * broad) * (0.94 + 0.12 * grain(slab + 3.0));
	float rough = 0.20 + 0.42 * relief.b * (0.6 + 0.5 * broad);
	vec2 lean = (relief.rg * 2.0 - 1.0) * 0.55;

	// Saw cuts between the slabs, sealed with something dark.
	vec2 cut = (fract(vec2(p.x / SLAB, (p.y + 21.6) / SLAB) + 0.5) - 0.5) * SLAB;
	float joint = max(line(cut.x, 0.006), line(cut.y, 0.006));
	float beside = max(exp(-abs(cut.x) * 26.0), exp(-abs(cut.y) * 26.0));
	colour *= 1.0 - 0.18 * beside * fine;

	// Rubber along the way in and out, and the marks of years of oil.
	float wander = clouds(vec2(p.y * 0.17, 3.0)) * 0.5;
	float tracks = exp(-pow((abs(p.x) - 1.55 - wander) * 3.1, 2.0)) + 0.7 * exp(-pow((p.x + 0.12 - wander * 0.6) * 5.5, 2.0));
	tracks *= smoothstep(0.32, 0.8, clouds(vec2(p.x * 19.0, p.y * 0.4))) * (0.35 + 0.65 * smoothstep(16.0, -20.0, p.y));
	colour *= 1.0 - 0.42 * tracks;
	float oil = smoothstep(0.80, 0.86, clouds(p * 1.35 + 11.0) * 0.8 + 0.2 * clouds(p * 7.0)) * smoothstep(0.45, 0.7, clouds(p * 0.19 + 4.0));
	colour *= 1.0 - 0.45 * oil;
	rough = mix(rough, 0.27, 0.7 * oil);

	// Paint: the line that aircraft follow, the ring they turn in, and lanes for people.
	float r = length(p);
	float yellow = line(p.x, 0.075) * step(8.45, r);
	yellow = max(yellow, line(r - 8.3, 0.06));
	yellow = max(yellow, line(abs(p.y - 8.3) - 0.0, 0.06) * step(abs(p.x), 1.4));
	float dash = smoothstep(0.38, 0.40, fract(atan(p.y, p.x) * 24.0 / PI)) * line(r - 8.62, 0.045);
	float lane = abs(p.x) - 13.9;
	float white = max(line(lane, 0.05), line(lane - 1.15, 0.05)) * step(abs(p.y), 21.5);
	float hatch = 0.0;
	float slant = fract((p.x + p.y) / 0.9);
	float bay = max(abs(abs(p.x) - 18.95) - 0.75, abs(abs(p.y + 0.0) - 20.2) - 0.8);
	hatch = step(bay, 0.0) * smoothstep(0.0, 0.01, slant) * (1.0 - smoothstep(0.5, 0.51, slant));
	hatch = max(hatch, line(bay, 0.05));
	yellow = max(yellow, hatch);
	float hold = smoothstep(0.16, 0.5, fine * 0.5 + scan.g * 0.9 + 0.28 * broad - 0.30 * tracks);
	float faded = mix(0.55, 1.0, broad) * hold;
	float edge = line(abs(p.x) - 0.11, 0.035) * step(8.45, r) * 0.8 * hold;
	colour = mix(colour, vec3(0.03), edge * 0.8);
	colour = mix(colour, vec3(0.72, 0.42, 0.035) * (0.75 + 0.35 * fine), yellow * faded * 0.94);
	colour = mix(colour, vec3(0.60, 0.07, 0.05) * (0.75 + 0.35 * fine), dash * faded * 0.9);
	colour = mix(colour, vec3(0.66, 0.67, 0.65) * (0.75 + 0.35 * fine), white * faded * 0.9);
	float paint = max(max(yellow, dash), white) * faded;
	rough = mix(rough, 0.34 + 0.2 * fine, paint * 0.8);
	lean *= 1.0 - 0.5 * paint;
	colour = mix(colour, vec3(0.035), joint * 0.85);
	rough = mix(rough, 0.7, joint);

	ALBEDO = colour;
	ROUGHNESS = clamp(rough, 0.12, 1.0);
	METALLIC = 0.0;
	SPECULAR = 0.55;
	vec3 n = normalize(vec3(lean.x, 1.0, -lean.y));
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);

	vec4 parts = texture(sheet, UV2);
	parts *= parts;
	vec2 on = p / cover + 0.5;
	vec4 left = all(greaterThan(on, vec2(0.0))) && all(lessThan(on, vec2(1.0))) ? texture(covered, on) : vec4(1.0);
	// A body of the tractor's height hides half the hall right beside it, and nearly all of it underneath.
	vec2 apart = abs(p - crawler.xy) - crawler.zw;
	float away = length(max(apart, vec2(0.0)));
	float within = max(min(max(apart.x, apart.y), 0.0) * 5.0, -8.0);
	left *= 1.0 - 0.94 * (away > 0.0 ? 0.5 - 0.5 * away / sqrt(away * away + 1.1) : 1.0 - 0.5 * exp(within));
	vec3 all_light = (glow * parts).rgb;
	vec3 light = (glow * (parts * left)).rgb;
	// Under the aircraft both shadows would add up; the deeper one counts.
	vec3 floor_of_shadow = min(light, all_light * (1.0 - share * keyed));
	shadowed = light - floor_of_shadow;
	IRRADIANCE = vec4(floor_of_shadow, 1.0);
	vec3 way = reflect((INV_VIEW_MATRIX * vec4(-VIEW, 0.0)).xyz, n);
	way.y = abs(way.y);
	vec4 seen = hall_seen(place, way, ROUGHNESS);
	float shut = dot(left, vec4(0.25));
	RADIANCE = vec4((shine * seen).rgb * mix(0.25, 1.0, smoothstep(0.1, 0.9, shut)), 1.0);
}

void light() {
	float facing = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	if (LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += mix(LIGHT_COLOR / PI * facing, shadowed, keyed) * ATTENUATION;
		vec3 half_way = normalize(LIGHT + VIEW);
		float a = ROUGHNESS * ROUGHNESS;
		float d = max(dot(NORMAL, half_way), 0.0);
		d = d * d * (a * a - 1.0) + 1.0;
		SPECULAR_LIGHT += (1.0 - keyed) * LIGHT_COLOR / PI * facing * ATTENUATION * 0.045 * a * a / (d * d * 4.0 * max(dot(NORMAL, VIEW), 0.12) * 0.5);
	} else {
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * facing * ATTENUATION;
	}
}
