shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;

float noise(vec2 p) {
	vec2 cell = floor(p);
	vec2 f = smoothstep(vec2(0.), vec2(1.), fract(p));
	float n = dot(cell, vec2(1., 57.));
	vec4 s = fract(sin(n + vec4(0., 1., 57., 58.)) * 43758.54);
	return mix(mix(s.x, s.y, f.x), mix(s.z, s.w, f.x), f.y);
}

void fragment() {
	float age = UV2.x;
	float x = UV.x * 2. - 1.;
	if (UV2.y < .5) {
		vec2 p = vec2(x * 2., UV.y);
		float billow = noise(p + age) * .65 + noise(p * 3. - age) * .35;
		float edge = abs(x + .22 * (billow - .5));
		ALBEDO = mix(vec3(.33, .36, .41), vec3(.96, .93, .86), billow);
		ALPHA = (1. - smoothstep(.05, .96, edge)) * (.44 + .46 * billow)
			* (1. - smoothstep(.05, 1., age)) * smoothstep(0., .012, age);
	} else if (UV2.y > 2.5) {
		// Brief flash, expanding pressure ring and a broken edge of cooling fire.
		vec2 q = UV * 2. - 1.;
		float d = length(q);
		float growth = 1. - exp(-age * 7.);
		float ring = (1. - smoothstep(.0, .055, abs(d - growth))) * exp(-age * 9.);
		float cloud = noise(q * 8. - age * 3.) * .62 + noise(q * 19. + age * 4.) * .38;
		float fire = .11 + .36 * growth + .52 * (cloud - .5) - d;
		float heat = smoothstep(-.05, .33, fire - age * .44);
		float flash = exp(-age * 18. - 6. * d * d);
		vec3 flame = mix(vec3(1.8, .14, .01), vec3(7., 3., .26), heat);
		ALBEDO = mix(flame, vec3(.08), smoothstep(.28, .63, age + .5 - cloud)) + 8. * flash;
		ALPHA = min(1., ring + flash + smoothstep(-.075, .05, fire) * (1. - smoothstep(.35, .85, age)));
	} else {
		float r = UV2.y < 1.5 ? abs(x) * .75 + UV.y : length(vec2(x, UV.y * 2. - 1.));
		float flicker = .93 + .07 * sin(117. * age);
		ALBEDO = vec3(3.2, .38, .04) + vec3(7., 6., 3.) * exp(-24. * r * r);
		ALPHA = exp(-5. * r * r) * flicker;
	}
}
