vec3 repaint(vec3 original, vec2 p, bool fin) {
	vec3 enamel = vec3(0.94,0.84,0.71);
	vec3 ribbon = vec3(0.98,0.085,0.022);
	vec3 accent = vec3(0.99,0.52,0.06);
	float sweep = p.x - p.y * 0.16;
	if (scheme == 2) {
		enamel = vec3(0.016,0.062,0.19);
		ribbon = vec3(0.91,0.69,0.13);
		accent = vec3(0.90,0.94,0.99);
		sweep = p.x - 0.32 - 0.53*p.y;
	} else if (scheme == 3) {
		enamel = vec3(0.018,0.32,0.35);
		ribbon = vec3(0.012,0.062,0.077);
		accent = vec3(0.61,0.94,0.75);
		sweep = p.x + 0.25*sin(2.5*p.y) - 0.83;
	}
	float w = clamp(fwidth(sweep), 0.012, 0.28);
	float band = 1.0 - smoothstep(0.25, 0.25+w, abs(sweep));
	float pin = 1.0 - smoothstep(0.055, 0.055+w, abs(abs(sweep)-0.39));
	vec3 dye = mix(enamel, ribbon, max(band, smoothstep(4.55,4.62,p.x)));
	dye = mix(dye, accent, max(pin,smoothstep(4.84,4.90,p.x)));
	if (fin) {
		dye = mix(ribbon, accent, smoothstep(9.7,9.78,p.x));
		dye = mix(dye, enamel, smoothstep(10.3,10.4,p.x));
	}
	return dye * clamp(original.g / 0.26, 0.05, 1.32);
}
