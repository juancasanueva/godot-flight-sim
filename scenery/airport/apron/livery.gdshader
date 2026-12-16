shader_type spatial;

// One shared surface. The fleet carries its airline colour in custom RGB
// and the contrasting tail colour index in A. UV.x is a per-face finish.
uniform bool night = false;
instance uniform vec4 airline = vec4(0.0);
varying vec3 lamps;
varying float cabin;
varying float gloss;

void vertex() {
	bool moving = airline.r > 0.0;
	vec4 scheme = moving ? airline : INSTANCE_CUSTOM;
	vec3 paint = scheme.rgb;
	vec3 accent = vec3(1.0, 0.55, 0.065);
	if (scheme.a > 0.65) {
		accent = vec3(0.98, 0.13, 0.055);
	} else if (scheme.a > 0.3) {
		accent = vec3(0.07, 0.75, 0.86);
	}
	int finish = int(round(UV.x));
	vec3 enamel = vec3(0.87, 0.9, 0.94);
	cabin = float(finish == 7);
	lamps = vec3(0.0);
	if (moving && finish >= 12 && finish <= 14) {
		// Bring the wheels up into the belly as the flight climbs away.
		float gear = smoothstep(25.0, 115.0, MODEL_MATRIX[3].y);
		VERTEX.y = mix(VERTEX.y, 3.25, gear);
		VERTEX.x *= 1.0 - 0.75 * gear;
	}
	gloss = float(finish == 3 || finish == 6 || finish == 7);
	switch (finish) {
		case 1: enamel = paint; break;
		case 2: enamel = accent; break;
		case 3: enamel = vec3(0.013, 0.036, 0.061); break;
		case 4: enamel = vec3(0.54, 0.61, 0.67); break;
		case 5: enamel = vec3(0.015, 0.018, 0.021); break;
		case 6: enamel = vec3(0.67, 0.72, 0.79); break;
		case 7: enamel = vec3(0.03, 0.055, 0.085); break;
		case 8: enamel = vec3(0.21, 0.24, 0.28); break;
		case 9: lamps = vec3(10.0, 8.5, 6.7); break;
		case 10: lamps = vec3(5.5, 0.01, 0.01); break;
		case 11: lamps = vec3(0.01, 4.2, 0.42); break;
		case 12: enamel = vec3(0.56); break;
		case 13: enamel = vec3(0.012); break;
		case 14: enamel = vec3(0.34); break;
		case 15: enamel = vec3(1.0, 0.39, 0.025); break;
		case 16: cabin = 3.0; break;
	}
	if (!moving) { lamps = vec3(0.0); }
	COLOR.rgb = enamel;
}

void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.43 - 0.23 * gloss;
	METALLIC = 0.12 + 0.38 * gloss;
	EMISSION = lamps;
	if (night) {
		EMISSION += vec3(1.35, 0.93, 0.54) * cabin;
	}
}
