uniform float storm;
uniform float drift;
uniform int samples = 30;
uniform float flash;
uniform vec3 strike;
uniform float night = 0.0;
#include "res://sky/cover.gdshaderinc"

float cloud(vec3 p, bool high, bool detail) {
	if (high) {
		// Wind shear across a thinner, banded mid-level deck.
		float h = (p.y-4.1)/1.15;
		float profile = smoothstep(0.0,0.28,h)*(1.0-smoothstep(0.62,1.0,h));
		vec3 q = p*vec3(0.34,1.8,0.73);
		float f = noise3(q)*0.58 + noise3(q*2.35)*0.29 + noise3(q*6.9)*0.13;
		return max(f - 0.536 + storm*0.135 - 0.17*(1.0-profile),0.0)*profile*7.0;
	}
	float h = (p.y-1.35)/1.55;
	float coverage = noise3(vec3(p.x*0.19,3.8,p.z*0.19));
	float profile = smoothstep(0.0, 0.15, h) * (1.0-smoothstep(0.35,1.0,h));
	vec3 q = p * vec3(0.55,0.93,0.55);
	float f = noise3(q)*0.49 + noise3(q*2.15)*0.27 + noise3(q*4.5)*0.14;
	f += detail ? noise3(q*10.0)*0.066 + noise3(q*23.0)*0.034 : 0.05;
	float band = 0.78 + 0.22*sin(p.x*2.7 + p.z*1.3 + sin(p.z*2.2));
	return max(f - 0.537 + 0.185*storm*band + (coverage-0.5)*0.38 - 0.29*(1.0-profile),0.0) * profile * 12.0;
}

vec4 deck(vec3 col, vec3 eye, vec3 d, bool high) {
	vec2 heights = high ? vec2(4.1,5.25) : vec2(1.35,2.9);
	vec3 wind = high ? vec3(0.027,0.0,0.011) : vec3(0.013,0.0,0.0);
	float dy = abs(d.y) < 0.001 ? 0.001 : d.y;
	vec2 limits = (heights - eye.y) / dy;
	float a = max(min(limits.x,limits.y),0.0);
	float b = min(max(limits.x,limits.y),32.0);
	if (b <= a) { return vec4(0.0); }
	int steps = high ? (samples*4+9)/10 : samples;
	float ds = (b-a)/float(steps);
	float jitter = textureLod(field, d.xy * 5.79, 0.0).b;
	vec3 light = vec3(0.0);
	float trans = 1.0;
	float mu = max(dot(d,sun),0.0);
	float phase = pow(mu,12.0);
	float dusk = 1.0-smoothstep(0.09,0.37,sun.y);
	vec3 ambient = mix(vec3(0.21,0.31,0.48),vec3(0.16,0.13,0.235),dusk);
	vec3 direct = mix(vec3(1.38,1.28,1.15),vec3(1.86,0.67,0.34),dusk);
	for (int i=0; i<steps; i++) {
		float t = a + (float(i)+jitter) * ds;
		vec3 p = eye + d*t + wind*drift;
		float v = cloud(p,high,true);
		if (v > 0.005) {
			float shadow = cloud(p+sun*0.18,high,false)*0.92 + cloud(p+sun*0.55,high,false)*1.17;
			if (!high) { shadow += cloud(p+sun*1.35,false,false)*0.87; }
			float lit = exp(-shadow);
			float height = smoothstep(heights.x,heights.y,p.y);
			vec3 indirect = ambient*(0.62+0.93*height) + vec3(0.10,0.065,0.05)*dusk;
			vec3 shade = indirect + direct*(0.48*lit+0.12*exp(-shadow*0.3))*(1.0+1.5*phase);
			shade += vec3(1.7,0.54,0.12)*pow(mu,72.0)*lit;
			shade *= mix(vec3(1.0), vec3(0.019,0.035,0.064), night);
			shade = mix(shade, (shade*0.15 + vec3(0.013,0.025,0.053)*(1.0-night)),storm);
			if (flash > 0.0) {
				vec3 dist = (eye + d*t) - strike;
				shade += vec3(1.9,2.1,3.8)*flash*exp(-dot(dist,dist)*0.18);
			}
			// Thin wisps near the sun transmit a warm forward-scattered halo.
			float alpha = 1.0-exp(-v*ds*3.4*(1.0-0.82*(1.0-storm)*pow(mu,48.0)));
			light += trans*alpha*mix(shade,col,1.0-exp(-0.026*t));
			trans *= 1.0-alpha;
			if (trans < 0.015) { break; }
		}
	}
	return vec4(light, 1.0-trans);
}


// March only the occupied slabs, composite in ray order from any altitude.
vec4 clouds(vec3 col, vec3 eye, vec3 d) {
	bool descending = d.y < 0.0;
	vec4 front = deck(col,eye,d,descending);
	if (front.a > 0.985) { return front; }
	return front + (1.0-front.a)*deck(col,eye,d,!descending);
}
