float noise3(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f*f*(3.0-2.0*f);
	vec2 uv = i.xz + vec2(37.0,17.0)*i.y + f.xz;
	vec2 pair = textureLod(field, (uv+0.5)/256.0, 0.0).rg;
	return mix(pair.x, pair.y, f.y);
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
	return 1.0 - 0.41*smoothstep(0.46,0.68,f);
}
