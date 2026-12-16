float noise3(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f*f*(3.0-2.0*f);
	vec2 uv = i.xz + vec2(37.0,17.0)*i.y + f.xz;
	vec2 pair = textureLod(field, (uv+0.5)/256.0, 0.0).rg;
	return mix(pair.x, pair.y, f.y);
}

float cloud(vec3 p) {
	float h = (p.y-1.35)/1.55;
	float profile = smoothstep(0.0, 0.15, h) * (1.0-smoothstep(0.35,1.0,h));
	vec3 q = p * vec3(0.63,0.96,0.63);
	float f = noise3(q)*0.55 + noise3(q*2.15)*0.26 + noise3(q*4.5)*0.13 + noise3(q*10.0)*0.06;
	return max(f - 0.563 - 0.21*(1.0-profile),0.0) * profile * 12.0;
}

vec4 clouds(vec3 col, vec3 eye, vec3 d) {
	float dy = abs(d.y) < 0.001 ? 0.001 : d.y;
	vec2 limits = (vec2(1.35,2.9) - eye.y) / dy;
	float a = max(min(limits.x,limits.y),0.0);
	float b = min(max(limits.x,limits.y),32.0);
	if (b <= a) { return vec4(0.0); }
	float ds = (b-a)/36.0;
	float jitter = textureLod(field, d.xy * 5.79, 0.0).b;
	vec3 light = vec3(0.0);
	float trans = 1.0;
	float phase = pow(max(dot(d,sun),0.0),8.0);
	for (int i=0; i<36; i++) {
		float t = a + (float(i)+jitter) * ds;
		vec3 p = eye + d*t;
		float v = cloud(p);
		if (v > 0.005) {
			float lit = exp(-cloud(p+sun*0.26)*1.6-cloud(p+sun*0.68)*0.75);
			vec3 indirect = mix(vec3(0.24,0.29,0.4),vec3(0.64,0.76,0.9),smoothstep(1.3,2.8,p.y));
			vec3 shade = indirect + vec3(1.4,1.04,0.81)*lit*(1.0+1.6*phase);
			float alpha = 1.0-exp(-v*ds*3.4);
			light += trans*alpha*mix(shade,col,1.0-exp(-0.034*t));
			trans *= 1.0-alpha;
			if (trans < 0.015) { break; }
		}
	}
	return vec4(light, 1.0-trans);
}
