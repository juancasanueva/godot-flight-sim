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
	return 17.0 * (RAYLEIGH*r*pr + AEROSOL*m*pm);
}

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
	return max(f - 0.545 - 0.21*(1.0-profile),0.0) * profile * 12.0;
}

vec3 clouds(vec3 col, vec3 eye, vec3 d) {
	float dy = abs(d.y) < 0.001 ? 0.001 : d.y;
	vec2 limits = (vec2(1.35,2.9) - eye.y) / dy;
	float a = max(min(limits.x,limits.y),0.0);
	float b = min(max(limits.x,limits.y),32.0);
	if (b <= a) { return col; }
	float ds = (b-a)/36.0;
	float jitter = fract(52.982 * fract(dot(d.xy,vec2(67.11,5.84))));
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
			vec3 shade = indirect + vec3(1.6,1.24,0.91)*lit*(1.0+1.6*phase);
			float alpha = 1.0-exp(-v*ds*3.4);
			light += trans*alpha*mix(shade,col,1.0-exp(-0.044*t));
			trans *= 1.0-alpha;
			if (trans < 0.015) { break; }
		}
	}
	return light + trans*col;
}

void sky() {
	vec3 d = EYEDIR;
	if (AT_CUBEMAP_PASS) {
		COLOR = mix(vec3(0.38,0.46,0.56),vec3(0.12,0.29,0.58),max(d.y,0.0));
	} else if (AT_HALF_RES_PASS) {
		vec3 eye = POSITION*0.001 + vec3(TIME*0.013,0.0,0.0);
		vec3 air = scattering(d, max(0.0,eye.y));
		air += vec3(7.5,4.0,1.8)*exp(-length(d-sun)*55.0);
		COLOR = clouds(air,eye,d);
	} else {
		COLOR = HALF_RES_COLOR.rgb;
		COLOR += vec3(26.0,18.0,10.0)*(1.0-smoothstep(0.0038,0.0054,length(d-sun))) * smoothstep(2.0,5.0,COLOR.r);
	}
}
