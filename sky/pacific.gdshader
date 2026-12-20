shader_type sky;
render_mode use_half_res_pass;

uniform sampler2D field : repeat_enable, filter_linear;
uniform vec3 sun;
uniform vec3 sun_tint : source_color;
uniform float sun_scatter;
uniform bool coastal_ridges = true;

const float EARTH = 6360.0; // kilometres
const vec3 RAYLEIGH = vec3(0.0058, 0.0135, 0.031);
const vec3 AEROSOL = vec3(0.0065);

float boundary(vec3 p, vec3 d, float radius) {
	float b = dot(p, d);
	return sqrt(max(0.0, b*b - dot(p,p) + radius*radius)) - b;
}

vec2 density(vec3 p) {
	return exp(-max(length(p) - EARTH, 0.0) / vec2(8.0, 1.2));
}

vec3 scattering(vec3 dir, float elevation) {
	vec3 d = normalize(vec3(dir.x, max(dir.y, 0.002), dir.z));
	vec3 origin = vec3(0.0, EARTH + elevation, 0.0);
	float distance = boundary(origin, d, EARTH + 62.0);
	vec2 depth = vec2(0.0);
	vec3 r = vec3(0.0);
	vec3 m = vec3(0.0);
	// Quadratic spacing keeps samples near the dense lower atmosphere.
	for (int i = 0; i < 12; i++) {
		float t = float(i) / 12.0;
		float ds = (2.0 * float(i) + 1.0) * distance / 144.0;
		vec3 p = origin + d * (distance*t*t + ds*0.5);
		vec2 local = density(p) * ds;
		vec2 optical = depth + 0.5 * local;
		float ls = boundary(p, sun, EARTH + 50.0) / 5.0;
		for (int j = 0; j < 5; j++) {
			optical += density(p + sun * (float(j) + 0.5) * ls) * ls;
		}
		vec3 transmission = exp(-RAYLEIGH * optical.x - AEROSOL * optical.y * 1.1);
		r += local.x * transmission;
		m += local.y * transmission;
		depth += local;
	}
	float mu = dot(d, sun);
	float pr = 0.05968 * (1.0 + mu*mu);
	float g = 0.77;
	float pm = 0.07958 * (1.0-g*g) / pow(1.0+g*g-2.0*g*mu, 1.5);
	return 13.0 * (RAYLEIGH*r*pr + AEROSOL*m*pm);
}

#include "res://sky/clouds.gdshaderinc"
#include "res://sky/beam.gdshaderinc"

// A broad summit and branching spurs. Use the same summit function on
// the sunward side to distinguish illuminated faces from shaded folds.
float summit(vec3 q) {
	return noise3(q)*0.54 + noise3(q*2.7)*0.27 + noise3(q*7.9)*0.13;
}

// Two inland Coast Range profiles beyond the surveyed terrain.
// Return silhouette coverage and light. Distances are in kilometres.
vec2 ridge(vec3 eye, vec3 d, float range_km, float scale) {
	vec3 p = eye + d*range_km;
	float inland = smoothstep(-0.74,-0.23,p.x/range_km);
	if (inland <= 0.0 || p.y > 2.0*scale) { return vec2(0.0); }
	if (p.y < 0.0) { return vec2(inland,0.0); }
	vec3 q = vec3(p.x*0.19,7.0,p.z*0.19);
	float broad = summit(q);
	float peaks = broad + noise3(q*21.0)*0.04 + noise3(q*53.0)*0.02;
	float height = (0.18 + peaks*peaks*1.72)*scale;
	float slope = broad - summit(q+vec3(sun.x,0.0,sun.z)*0.063);
	float facet = smoothstep(-0.06,0.09,slope)*smoothstep(0.0,height,p.y);
	return vec2(inland*(1.0-smoothstep(height-0.024,height+0.024,p.y)),facet);
}

// Keep the low-sun disk out of the half-resolution pass. Its opacity
// comes from the same optical depth as the silver lining on the clouds.
void sky() {
	vec3 d = EYEDIR;
	float dusk = 1.0-smoothstep(0.10,0.38,sun.y);
	float mu = max(0.0,dot(sun,d));
	if (AT_CUBEMAP_PASS) {
		vec3 horizon = mix(vec3(0.46,0.57,0.7),vec3(0.69,0.43,0.30),dusk*mu);
		COLOR = mix(horizon,vec3(0.095,0.20,0.42),smoothstep(0.0,0.82,d.y));
		COLOR *= mix(0.32,1.0,smoothstep(-0.2,0.05,d.y));
		COLOR += vec3(2.6,1.44,0.77) * pow(mu,110.0);
		COLOR *= mix(vec3(1.0),vec3(0.038,0.063,0.11),night);
		COLOR *= 1.0 - 0.63*storm;
		COLOR += flash*vec3(0.18,0.26,0.43);
	} else if (AT_HALF_RES_PASS) {
		vec3 eye = POSITION*0.001;
		// At and below the horizon haze is opaque, and full night replaces
		// daylight. Neither needs the nested atmospheric integration.
		vec3 air = vec3(0.0);
		if (d.y > 0.0 && night < 1.0) { air = scattering(d, max(0.0,eye.y)); }
		float sunset = dusk * (0.25 + 0.75*mu*mu);
		float haze = exp(-max(d.y,0.0)*6.8);
		vec3 horizon = mix(vec3(0.49,0.64,0.82),vec3(1.65,0.50,0.15),sunset);
		// Reduce multiple-scattering glare in the forward lobe before tone mapping.
		air = air / (1.0 + air * 0.54);
		air = mix(air * vec3(0.54,0.68,0.97),horizon,haze);
		air += sunset * vec3(0.52,0.085,0.01)*pow(mu,18.0);
		air += dusk * vec3(0.22,0.045,0.075) * exp(-abs(d.y-0.18)*6.0);
		// Thin upper-level streaks remain overhead when flying above the deck.
		vec2 q = (eye.xz+vec2(drift*0.022,0.0)+d.xz*(8.0-eye.y)/max(0.04,d.y))*vec2(0.17,0.55);
		float wisps = noise3(vec3(q,1.0))*0.54 + noise3(vec3(q*2.7,4.0))*0.31
			+ noise3(vec3(q*7.0,8.0))*0.15;
		wisps = smoothstep(0.48,0.8,wisps) * smoothstep(0.04,0.4,d.y);
		air = mix(air, mix(vec3(1.1),vec3(1.1,0.58,0.44),dusk),wisps*0.43);
		if (night > 0.0) {
			float glow = max(dot(d.xz,vec2(0.77,0.63)),0.0);
			vec3 dark = vec3(0.003,0.009,0.025) + haze * (vec3(0.027,0.045,0.082)
				+ vec3(0.17,0.067,0.022)*pow(glow,5.0));
			dark += vec3(0.022,0.039,0.069)*pow(mu,18.0);
			air = mix(air,dark,night);
		}
		vec2 column = eye.xz + d.xz*min(10.0,1.6/max(0.01,d.y)) + vec2(drift*0.013,0.0);
		float local = storm*mix(0.25,1.0,front_strength(column));
		air = mix(air,vec3(0.14,0.19,0.26)*(1.0-0.91*night)*(0.64+0.36*haze),local);
		// In fair weather the ridges are silhouetted against the haze.
		float horizon_fog = mix(1.0-smoothstep(0.0,0.18,d.y),haze,night);
		// Geometry gets directional sun scatter from Forward+ fog, but
		// the sky integrates its own haze. Match the forward lobe here.
		vec3 lit_haze = distance_haze + sun_tint * (PI * sun_scatter * pow(mu,8.0));
		if (storm == 0.0) {
			air = mix(air,lit_haze,horizon_fog);
		}
		float occlusion = 0.0;
		if (coastal_ridges && d.y < 0.1) {
			vec2 distant = ridge(eye,d,49.0,1.85);
			vec2 foothills = ridge(eye,d,32.0,1.03);
			// Lose the ridge bases in haze before they meet the ocean's
			// far edge, including the longer sightlines at screen corners.
			float relief = smoothstep(0.0,0.014,d.y + eye.y/100.0);
			distant.x *= relief;
			foothills.x *= relief;
			vec3 slate = mix(vec3(0.105,0.163,0.27),vec3(0.006,0.011,0.024),night);
			vec3 glow = mix(vec3(0.13,0.15,0.12),vec3(0.36,0.13,0.04),dusk)*(1.0-night);
			float clarity = (1.0-0.85*local)*(1.0-0.51*pow(mu,14.0));
			air = mix(air,slate+glow*distant.y,distant.x*0.27*clarity);
			air = mix(air,slate+glow*foothills.y,foothills.x*0.45*clarity);
			occlusion = max(distant.x,foothills.x);
		}
		if (flash > 0.0) {
			float pulse = max(0.0,dot(d,normalize(strike-eye)));
			air += flash*vec3(0.32,0.42,0.79)*pow(pulse,8.0);
		}
		if (storm > 0.0) {
			// Meet the fog on distant geometry, including its flash. Let
			// daylight and sunset colours return above the horizon.
			air = mix(air,lit_haze,horizon_fog);
		}
		vec4 bank = vec4(0.0);
		float sky_weight = sky_cloud_weight(eye.y,d.y);
		if (sky_weight > 0.0) {
			bank = clouds(air,eye,d,32.0);
			// The depth pass covers (1-weight)*alpha of this result.
			// Compensate for that transmission so opacity stays constant.
			bank *= sky_weight / max(0.0001,1.0-(1.0-sky_weight)*bank.a);
		}
		COLOR = bank.rgb + (1.0-bank.a)*air;
		// Overlap the near grid for a forward-scattering halo. Sample the same
		// projected holes along each sightline so the rays follow the sun.
		float length_km = min(16.0,(1.35-eye.y)/max(d.y,0.01)) - 0.6;
		float strength = smoothstep(0.32,0.94,mu)*(1.0-night)*(1.0-storm);
		strength *= smoothstep(0.0,0.08,d.y)*smoothstep(0.0,0.11,sun.y);
		if (length_km > 0.0 && strength > 0.0) {
			float rays = 0.0;
			int taps = clamp(samples / 2, 8, 18);
			float jitter = 0.41 + 0.18*textureLod(field,d.xy*5.79,0.0).b;
			for (int i=0; i<taps; i++) {
				float t = 0.6 + (float(i)+jitter)*length_km/float(taps);
				rays += beam(eye+d*t,sun,drift);
			}
			vec3 tint = mix(vec3(0.87,0.93,1.0),vec3(1.0,0.65,0.24),dusk);
			float haze_depth = strength * (1.0 - exp(-0.28 * length_km));
			float transmission = rays / float(taps);
			COLOR *= 1.0 - 0.68 * haze_depth * (1.0 - transmission);
			COLOR += tint * transmission * haze_depth * 1.65;
		}
		ALPHA = (1.0-bank.a)*(1.0-occlusion);
	} else {
		float radius = length(d-sun);
		vec3 aureole = vec3(3.5,1.17,0.26)*exp(-19.0*radius);
		// Thin ice-cloud halo at 22 degrees, with a warmer inner edge.
		vec3 rim = (radius-vec3(0.379,0.389,0.396))*61.0;
		vec3 halo = exp(-rim*rim)*vec3(0.16,0.13,0.11);
		vec3 disc = vec3(23.0,15.0,7.0)*(1.0-smoothstep(0.013,0.015,radius));
		if (night > 0.0) {
			// Cubic cells keep star locations fixed as the camera banks.
			vec3 p = d*178.0;
			float mark = noise3(floor(p));
			float star = smoothstep(0.990,1.0,mark) * smoothstep(0.06,0.29,d.y)
				* (1.0-smoothstep(0.03,0.28,length(fract(p)-0.5)));
			disc = mix(disc,vec3(2.4,2.7,3.3) * (1.0-smoothstep(0.012,0.013,radius)),night);
			aureole = mix(aureole,vec3(0.19,0.24,0.38)*exp(-25.0*radius) + vec3(1.5)*star,night);
		}
		// At the horizon the fog lobe already supplies the glow.
		aureole *= smoothstep(0.0,0.06,d.y);
		halo *= smoothstep(0.0,0.17,d.y)*(1.0-0.92*night);
		COLOR = HALF_RES_COLOR.rgb + (disc+aureole+halo)*HALF_RES_COLOR.a*(1.0-storm)*smoothstep(0.0,0.066,sun.y);
	}
}
