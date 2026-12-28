uniform float storm;
uniform vec3 distance_haze : source_color;
uniform float drift;
uniform int samples = 30;
uniform float flash;
uniform vec3 strike;
uniform float night = 0.0;
uniform float aloft = 0.0; // 1 for an eye far above the clouds,
uniform vec4 survey = vec4(-1000.0, -1000.0, 1000.0, 1000.0); // which sees where the map ends, in km.
#include "res://sky/cover.gdshaderinc"

float cover_bias(vec3 p) {
	float coverage = noise3(vec3(p.x*0.19,3.8,p.z*0.19));
	float band = front_strength(p.xz);
	float rain = storm > 0.0 ? storm*mix(0.15,1.0,band)*rain_band(p.xz) : 0.0;
	float bias = (coverage-0.5)*0.38 + 0.12*(band-0.75) + 0.26*rain;
	if (aloft > 0.0) {
		// A sea of clouds takes over where the survey ends.
		vec2 q = p.xz - vec2(0.013*drift,0.0);
		vec2 past = max(survey.xy-q,q-survey.zw);
		bias += aloft*0.36*smoothstep(-3.0,0.5,max(past.x,past.y));
	}
	return bias;
}

float cloud_density(vec3 p, bool high, bool detail, float bias) {
	if (high) {
		// Wind shear across a thinner, banded mid-level deck.
		float h = (p.y-4.1)/1.15;
		float profile = smoothstep(0.0,0.28,h)*(1.0-smoothstep(0.62,1.0,h));
		vec3 q = p*vec3(0.34,1.8,0.73);
		float f = noise3(q)*0.58 + noise3(q*2.35)*0.29 + noise3(q*6.9)*0.13;
		if (detail) { f += (noise3(q*16.0)-0.5)*0.07; }
		// Thin the cirrus on the dry side so towers are visible in relief.
		float cover = storm*0.135;
		if (storm > 0.9) {
			cover = -0.07 + 0.125*front_strength(p.xz-vec2(0.014,0.011)*drift);
		}
		return max(f - 0.536 + cover - 0.17*(1.0-profile),0.0)*profile*7.0;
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

// Coordinates follow the low-level flow. Trace the overhanging ice cap
// back to its parent shower, keeping the column rooted at cloud base.
float tower_density(vec3 p, bool detail) {
	float cap = smoothstep(4.7,5.8,p.y);
	float curl = (noise3(p*1.35)-0.5)*smoothstep(1.55,3.8,p.y);
	p.xz += vec2(1.1,-0.72)*curl;
	p.x += cap*0.85;
	float cell = rain_band(p.xz)*mix(0.15,1.0,front_strength(p.xz));
	if (cell < 0.2) { return 0.0; }
	vec3 q = p*vec3(0.81,1.05,0.81);
	float lobes = 0.62*noise3(q) + 0.26*noise3(q*2.7);
	lobes += detail ? 0.12*noise3(q*7.9) : 0.06;
	float profile = smoothstep(1.35,1.75,p.y)*(1.0-smoothstep(6.25,6.8,p.y));
	float threshold = 0.65 - cap*0.17 + smoothstep(5.5,6.8,p.y)*0.43;
	return max(0.0,cell - threshold + (lobes-0.5)*0.56)*profile*5.0;
}

float storm_density(vec3 p, bool detail) {
	float v = tower_density(p,detail);
	if (p.y < 2.9) {
		v = max(v,cloud(p,false,detail));
	} else if (p.y > 4.1 && p.y < 5.25) {
		// Subtract the low wind before applying the upper deck's shear.
		v = max(v,cloud(p+vec3(0.014,0.0,0.011)*drift,true,detail));
	}
	return v;
}

float storm_shadow(vec3 p, float density) {
	float span = min((6.8-p.y)/max(sun.y,0.04),2.6);
	int taps = samples >= 30 ? 3 : 2;
	float tau = density*0.06;
	for (int j=0; j<taps; j++) {
		float fraction = (float(j)+0.5)/float(taps);
		tau += storm_density(p + sun*span*fraction*fraction,false)*2.0*fraction*0.94/float(taps);
	}
	return tau*span*3.4;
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
	bool convective = storm > 0.9;
	vec2 heights = high ? vec2(4.1,5.25) : vec2(1.35,2.9);
	if (convective) { heights.y = 6.8; }
	vec3 wind = high ? vec3(0.027,0.0,0.011) : vec3(0.013,0.0,0.0);
	float dy = abs(d.y) < 0.00001 ? 0.00001 : d.y;
	vec2 limits = (heights - eye.y) / dy;
	float a = max(min(limits.x,limits.y),0.0);
	float b = min(max(limits.x,limits.y),limit);
	// Dense storms need the sample budget nearer the observer; fade the
	// last few kilometres into the weather haze instead of a hard cutoff.
	if (convective) { b = min(b,22.0); }
	if (b <= a) { return vec4(0.0); }
	int steps = high ? (samples*4+9)/10 : samples;
	// One continuous volume in a thunderstorm, not a third ray march.
	if (convective) { steps += (samples*4+9)/10; }
	// Quadratic intervals resolve nearby wisps even on a 32 km sightline.
	// Blend back to equal steps when the entire slab is distant.
	float focus = 1.0-smoothstep(0.0,2.0,a);
	// Use a full step of jitter along each ray. Sampling only d.xy
	// correlates adjacent rays looking east or west into visible rows.
	vec3 hash_ray = fract(d*vec3(443.897,441.423,437.195));
	hash_ray += dot(hash_ray,hash_ray.yzx+19.19);
	float jitter = fract((hash_ray.x+hash_ray.y)*hash_ray.z);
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
		float bias = high || convective ? 0.0 : cover_bias(p);
		float v = convective ? storm_density(p,true) : cloud_density(p,high,true,bias);
		if (convective) { v *= 1.0-smoothstep(16.0,22.0,t); }
		if (v > 0.005) {
			float shadow = convective ? storm_shadow(p,v) : optical_depth(p,high,v,bias);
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
				float bounce = convective ? 0.14+0.52*height : 0.15;
				shade = mix(shade, (shade*bounce + vec3(0.013,0.025,0.053)*(1.0-night)),local);
				if (night > 0.0) {
					// Light reflected from below enters the base independently
					// of direct moonlight. Dense lobes scatter less than wisps.
					float underside = (1.0-smoothstep(1.45,3.8,p.y))/(1.0+1.4*v);
					shade += night*local*distance_haze*vec3(1.32,1.12,0.86)*(0.12+0.86*underside+0.24*diffuse);
				}
			}
			if (flash > 0.0) {
				vec3 dist = (eye + d*t) - strike;
				dist.y -= clamp(dist.y,0.0,1.95);
				shade += vec3(1.0,1.2,2.3)*flash*exp(-dot(dist,dist)*0.23);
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


// Look down through the same full-resolution clouds on both sides of
// the far plane. Blend into the cheaper sky pass just below horizontal,
// not at a deck altitude where a climb would switch the whole sky at once.
float sky_cloud_weight(float height, float dy) {
	if (height <= 1.35) { return 1.0; }
	if (storm > 0.9) { return 0.0; }
	return smoothstep(-0.012,0.0,dy);
}

// March only the occupied slabs, composite in ray order from any altitude.
vec4 clouds(vec3 col, vec3 eye, vec3 d, float limit) {
	bool descending = d.y < 0.0 && storm <= 0.9;
	vec4 front = deck(col,eye,d,descending,limit);
	if (storm > 0.9 || front.a > 0.985) { return front; }
	return front + (1.0-front.a)*deck(col,eye,d,!descending,limit);
}
