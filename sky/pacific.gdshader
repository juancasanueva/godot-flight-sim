shader_type sky;
render_mode use_half_res_pass;

uniform sampler2D field : repeat_enable, filter_linear;
uniform vec3 sun;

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

void sky() {
	vec3 d = EYEDIR;
	if (AT_CUBEMAP_PASS) {
		COLOR = mix(vec3(0.38,0.46,0.56),vec3(0.12,0.29,0.58),max(d.y,0.0));
	} else if (AT_HALF_RES_PASS) {
		vec3 eye = POSITION*0.001 + vec3(TIME*0.013,0.0,0.0);
		vec3 air = scattering(d, max(0.0,eye.y));
		air += vec3(7.5,4.0,1.8)*exp(-length(d-sun)*55.0);
		// Blend the near-horizon aerosol layer into the same haze as distant terrain.
		float haze = (1.0-smoothstep(0.0,0.16,d.y)) * (1.0-pow(max(dot(d,sun),0.0),6.0));
		air = mix(air, vec3(0.47,0.60,0.77),haze*0.84);
		vec4 bank = clouds(air,eye,d);
		COLOR = bank.rgb + (1.0-bank.a)*air;
	} else {
		COLOR = HALF_RES_COLOR.rgb;
		COLOR += vec3(26.0,18.0,10.0)*(1.0-smoothstep(0.0038,0.0054,length(d-sun))) * smoothstep(2.0,5.0,COLOR.r);
	}
}
