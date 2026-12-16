uniform float night = 0.0;
#include "res://sky/cover.gdshaderinc"

float cloud(vec3 p) {
	float h = (p.y-1.35)/1.55;
	float coverage = noise3(vec3(p.x*0.19,3.8,p.z*0.19));
	float profile = smoothstep(0.0, 0.15, h) * (1.0-smoothstep(0.35,1.0,h));
	vec3 q = p * vec3(0.55,0.93,0.55);
	float f = noise3(q)*0.49 + noise3(q*2.15)*0.27 + noise3(q*4.5)*0.14
		+ noise3(q*10.0)*0.066 + noise3(q*23.0)*0.034;
	return max(f - 0.537 + (coverage-0.5)*0.38 - 0.29*(1.0-profile),0.0) * profile * 12.0;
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
	float mu = max(dot(d,sun),0.0);
	float phase = pow(mu,12.0);
	float dusk = 1.0-smoothstep(0.09,0.37,sun.y);
	vec3 ambient = mix(vec3(0.21,0.31,0.48),vec3(0.16,0.13,0.235),dusk);
	vec3 direct = mix(vec3(1.38,1.28,1.15),vec3(1.86,0.67,0.34),dusk);
	for (int i=0; i<36; i++) {
		float t = a + (float(i)+jitter) * ds;
		vec3 p = eye + d*t;
		float v = cloud(p);
		if (v > 0.005) {
			float shadow = cloud(p+sun*0.18)*0.92 + cloud(p+sun*0.55)*1.17
				+ cloud(p+sun*1.35)*0.87;
			float lit = exp(-shadow);
			float height = smoothstep(1.35,2.77,p.y);
			vec3 indirect = ambient*(0.62+0.93*height) + vec3(0.10,0.065,0.05)*dusk;
			vec3 shade = indirect + direct*(0.48*lit+0.12*exp(-shadow*0.3))*(1.0+1.5*phase);
			shade += vec3(1.7,0.54,0.12)*pow(mu,72.0)*lit;
			shade *= mix(vec3(1.0), vec3(0.019,0.035,0.064), night);
			// Thin wisps near the sun transmit a warm forward-scattered halo.
			float alpha = 1.0-exp(-v*ds*3.4*(1.0-0.82*pow(mu,48.0)));
			light += trans*alpha*mix(shade,col,1.0-exp(-0.026*t));
			trans *= 1.0-alpha;
			if (trans < 0.015) { break; }
		}
	}
	return vec4(light, 1.0-trans);
}
