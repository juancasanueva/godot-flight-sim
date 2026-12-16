uniform float storm;
uniform float drift;
uniform int samples = 30;
uniform float flash;
uniform vec3 strike;
uniform float night = 0.0;
#include "res://sky/cover.gdshaderinc"

float cover_bias(vec3 p) {
	float coverage = noise3(vec3(p.x*0.19,3.8,p.z*0.19));
	float band = front_strength(p.xz);
	float rain = storm > 0.0 ? storm*mix(0.15,1.0,band)*rain_band(p.xz) : 0.0;
	return (coverage-0.5)*0.38 + 0.12*(band-0.75) + 0.26*rain;
}

float cloud_density(vec3 p, bool high, bool detail, float bias) {
	if (high) {
		// Wind shear across a thinner, banded mid-level deck.
		float h = (p.y-4.1)/1.15;
		float profile = smoothstep(0.0,0.28,h)*(1.0-smoothstep(0.62,1.0,h));
		vec3 q = p*vec3(0.34,1.8,0.73);
		float f = noise3(q)*0.58 + noise3(q*2.35)*0.29 + noise3(q*6.9)*0.13;
		if (detail) { f += (noise3(q*16.0)-0.5)*0.07; }
		return max(f - 0.536 + storm*0.135 - 0.17*(1.0-profile),0.0)*profile*7.0;
	}
	float h = (p.y-1.35)/1.55;
	float profile = smoothstep(0.0, 0.15, h) * (1.0-smoothstep(0.35,1.0,h));
	vec3 q = p * vec3(0.55,0.93,0.55);
	float f = noise3(q)*0.49 + noise3(q*2.15)*0.27 + noise3(q*4.5)*0.14;
	float threshold = 0.537 + 0.29*(1.0-profile) - bias;
	if (detail) {
		// Even three maximum noise values add only 0.12. This skips
		// erosion in clear air without dropping a single occupied sample.
		if (f + 0.12 <= threshold) { return 0.0; }
		// Curl and erode the fine scales around the larger convective lobes.
		vec3 rim = q + vec3(0.47,0.25,-0.41)*(f-0.45);
		f += noise3(rim*10.0)*0.075 + noise3(rim*23.0)*0.045 + noise3(rim*49.0)*0.02 - 0.02;
	} else {
		f += 0.05;
	}
	return max(f - threshold,0.0) * profile * 12.0;
}

// Also used by canopy reflections.
float cloud(vec3 p, bool high, bool detail) {
	return cloud_density(p, high, detail, high ? 0.0 : cover_bias(p));
}

float optical_depth(vec3 p, bool high, float density, float bias) {
	float top = high ? 5.25 : 2.9;
	float span = min((top-p.y)/max(sun.y,0.04),1.85);
	vec3 ray = sun*span;
	// Only the shadow ray interpolates the broad weather envelope.
	// Keep every density tap and resample narrow rain bands in storms.
	float end_bias = high ? 0.0 : cover_bias(p+ray*0.79);
	// Weight each tap by its share of the path, not by sample count:
	// switching the extra contact tap on must not darken the whole sky.
	float tau = density*0.08;
	if (samples >= 30) {
		float contact = cloud_density(p+ray*0.045,high,true,mix(bias,end_bias,0.045/0.79));
		tau = density*0.0225 + contact*0.08;
	}
	float near_bias = mix(bias,end_bias,0.16/0.79);
	float far_bias = mix(bias,end_bias,0.43/0.79);
	if (!high && storm > 0.0) {
		near_bias = cover_bias(p+ray*0.16);
		far_bias = cover_bias(p+ray*0.43);
	}
	float split = high ? 0.39 : 0.295;
	tau += cloud_density(p+ray*0.16,high,false,near_bias)*(split-(samples >= 30 ? 0.1025 : 0.08));
	tau += cloud_density(p+ray*(high ? 0.62 : 0.43),high,false,far_bias)*(high ? 0.61 : 0.315);
	if (!high) { tau += cloud_density(p+ray*0.79,false,false,end_bias)*0.39; }
	return tau*span*3.4;
}

vec4 deck(vec3 col, vec3 eye, vec3 d, bool high, float limit) {
	vec2 heights = high ? vec2(4.1,5.25) : vec2(1.35,2.9);
	vec3 wind = high ? vec3(0.027,0.0,0.011) : vec3(0.013,0.0,0.0);
	float dy = abs(d.y) < 0.00001 ? 0.00001 : d.y;
	vec2 limits = (heights - eye.y) / dy;
	float a = max(min(limits.x,limits.y),0.0);
	float b = min(max(limits.x,limits.y),limit);
	if (b <= a) { return vec4(0.0); }
	int steps = high ? (samples*4+9)/10 : samples;
	// Quadratic intervals resolve nearby wisps even on a 32 km sightline.
	// Blend back to equal steps when the entire slab is distant.
	float focus = 1.0-smoothstep(0.0,2.0,a);
	float jitter = 0.30 + textureLod(field, d.xy * 5.79, 0.0).b*0.40;
	float edge = a;
	vec3 light = vec3(0.0);
	float trans = 1.0;
	float mu = max(dot(d,sun),0.0);
	float phase = pow(mu,12.0);
	float dusk = 1.0-smoothstep(0.09,0.37,sun.y);
	vec3 ambient = mix(vec3(0.21,0.31,0.48),vec3(0.16,0.13,0.235),dusk);
	vec3 direct = mix(vec3(1.38,1.28,1.15),vec3(1.86,0.67,0.34),dusk);
	vec3 silver = mix(vec3(2.4,2.38,2.29),vec3(2.75,1.35,0.57),dusk)
		* (0.36*phase+pow(mu,64.0))*(1.0-night);
	float extinction = 3.4*(1.0-0.82*(1.0-storm)*pow(mu,48.0));
	for (int i=0; i<steps; i++) {
		float x = float(i+1)/float(steps);
		float next_edge = mix(a,b,mix(x,x*x,focus));
		float ds = next_edge-edge;
		float t = edge + jitter*ds;
		edge = next_edge;
		vec3 p = eye + d*t + wind*drift;
		float bias = high ? 0.0 : cover_bias(p);
		float v = cloud_density(p,high,true,bias);
		if (v > 0.005) {
			float shadow = optical_depth(p,high,v,bias);
			float lit = exp(-shadow);
			float height = smoothstep(heights.x,heights.y,p.y);
			vec3 indirect = ambient*(0.62+0.93*height) + vec3(0.10,0.065,0.05)*dusk;
			float diffuse = exp(-0.32*shadow);
			indirect *= 0.65 + 0.35*diffuse;
			vec3 shade = indirect + direct*(0.48*lit+0.15*diffuse)*(1.0+1.15*phase);
			// A backlit edge needs both a clear path to the sun and a
			// translucent foreground. Dense cores stay in blue shade.
			shade += silver*lit*trans*(1.0-smoothstep(0.16,1.45,v));
			shade *= mix(vec3(1.0), vec3(0.019,0.035,0.064), night);
			if (storm > 0.0) {
				float local = storm*mix(0.25,1.0,front_strength((eye+d*t).xz+vec2(drift*0.013,0.0)));
				shade = mix(shade, (shade*0.15 + vec3(0.013,0.025,0.053)*(1.0-night)),local);
			}
			if (flash > 0.0) {
				vec3 dist = (eye + d*t) - strike;
				shade += vec3(1.9,2.1,3.8)*flash*exp(-dot(dist,dist)*0.18);
			}
			// Thin wisps near the sun transmit a warm forward-scattered halo.
			float alpha = 1.0-exp(-v*ds*extinction);
			light += trans*alpha*mix(shade,col,1.0-exp(-0.026*t));
			trans *= 1.0-alpha;
			if (trans < 0.015) { break; }
		}
	}
	return vec4(light, 1.0-trans);
}


// March only the occupied slabs, composite in ray order from any altitude.
vec4 clouds(vec3 col, vec3 eye, vec3 d, float limit) {
	bool descending = d.y < 0.0;
	vec4 front = deck(col,eye,d,descending,limit);
	if (front.a > 0.985) { return front; }
	return front + (1.0-front.a)*deck(col,eye,d,!descending,limit);
}
