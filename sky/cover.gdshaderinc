uniform float cloud_time;
uniform vec2 front_cycle = vec2(0.0);

float noise3(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f*f*(3.0-2.0*f);
	vec2 uv = i.xz + vec2(37.0,17.0)*i.y + f.xz;
	vec2 pair = textureLod(field, (uv+0.5)/256.0, 0.0).rg;
	return mix(pair.x, pair.y, f.y);
}

float front_strength(vec2 p) {
	float curve = sin(0.47*p.y);
	float axis = p.x + 0.42*p.y + 1.2*curve;
	float ridge = cos(axis*0.32);
	float edge = ridge + front_cycle.x*(1.0-0.4*curve);
	return smoothstep(-0.4,0.42,edge)*(1.0-front_cycle.y*(1.0-smoothstep(0.5,0.91,ridge)));
}

// Coordinates in kilometres in the low deck's moving frame. Keep the
// drizzle floor separate from the optically dense cores of the showers.
float rain_band(vec2 p) {
	float band = sin(p.x*2.7 + p.y*1.3 + sin(p.y*2.2));
	float core = noise3(vec3(p.x*0.42,2.6,p.y*0.29)) + band*0.105;
	return 0.17 + 0.06*band + 0.77*smoothstep(0.39,0.69,core);
}

// A projected sample of the same low frequencies used by the cloud layer.
// Broad shadows move with the air mass rather than with the camera.
float cloud_light(vec3 world_pos, vec3 to_sun, float time) {
	vec3 p = world_pos * 0.001;
	p += to_sun * (1.93-p.y) / max(to_sun.y,0.085);
	p.x += time * 0.013;
	float coverage = noise3(vec3(p.x*0.19,3.8,p.z*0.19));
	vec3 q = p * vec3(0.55,0.93,0.55);
	float f = noise3(q)*0.49 + noise3(q*2.15)*0.27 + 0.12 + (coverage-0.5)*0.38;
	f += 0.12*(front_strength(p.xz)-0.75);
	return 1.0 - 0.41*smoothstep(0.46,0.68,f);
}
