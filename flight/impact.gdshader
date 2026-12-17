shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, skip_vertex_transform, fog_disabled;

uniform sampler2D field : repeat_enable, filter_linear_mipmap;
uniform float age;
uniform float night;
uniform bool water;
uniform vec3 drift;

varying flat vec3 seed;
varying flat float phase;
varying flat float group;
varying flat float fade;

// The first quad lies on the surface. The rest are camera-facing banks
// of spray/dust, rolling fire and smoke, ejecta plumes and ballistic flecks.
void vertex() {
	float id = float(INSTANCE_ID);
	seed = fract(vec3(.7548777, .5698403, .438289) * (id + 7.0));
	float angle = id * 2.399963 + seed.z * .57;
	vec3 dir = vec3(cos(angle), 0.0, sin(angle));
	vec3 p = vec3(0.0);
	vec3 axis = vec3(0.0);
	vec2 size = vec2(0.0);
	float t = age;
	fade = 1.0;
	phase = age;
	if (id == 0.0) {
		group = 0.0;
		float radius = 3.0 + 39.0 * (1.0-exp(-t*1.35));
		p = vec3(VERTEX.x, 0.0, VERTEX.y) * radius * 2.25;
		p.y = .43;
		fade = 1.0 - smoothstep(.18, water ? 3.2 : 1.15, t);
	} else if (id < 21.0) {
		group = 1.0;
		float spread = 1.0 - exp(-t*2.15);
		p = dir * (4.0 + 15.0*seed.y) * spread;
		p.y = 1.0 + t * (water ? .55 : 1.35);
		size = vec2(1.5, .85) * (3.0+12.0*spread) * (.6+.65*seed.z);
		fade = .75 * (1.0 - smoothstep(.35, 2.7 + seed.x, t));
	} else if (id < 51.0) {
		group = 2.0;
		t -= seed.z * .35;
		if (id == 21.0) { t = age; }
		float grow = 1.0-exp(-max(t,0.0)*5.0);
		p = dir * (1.0 + seed.y*9.0) * grow + drift*max(t,0.0);
		p.y = 1.0 + grow * (2.0+seed.x*7.0) + max(t,0.0) * (1.8+seed.x*3.7);
		size = vec2((5.5 + grow * (5.0+8.0*seed.z) + max(t,0.0)*1.8) * (water ? .76 : 1.0));
		phase = max(t,0.0) * (water ? 1.78 : 1.0);
		fade = step(0.0,t) * (1.0-smoothstep(.86, (water ? 2.1 : 4.0)+seed.y*1.4,t));
	} else if (!water && id < 60.0) {
		// Lower tongues keep burning as the main column lifts off the ground.
		group = 2.0;
		p = dir * (2.0 + seed.y*6.0);
		p.y = 1.0;
		float flicker = sin(t*9.0 + id) + sin(t*17.0 - id);
		size = vec2(5.0, 6.0 + 1.4*flicker + seed.z*5.0);
		phase = .57 + .21*t + .08*flicker;
		fade = smoothstep(.7,1.4,t) * (1.0-smoothstep(2.0,4.7,t));
	} else if (id < 92.0) {
		group = 3.0;
		t = max(0.0,t - seed.y*.17 - (water ? .13 : 0.0));
		float lift = water ? 14.0 + 36.0*seed.x : 6.0 + 16.0*seed.x;
		axis = dir * (8.0 + 24.0*seed.z) + vec3(0.0, lift, 0.0);
		p = axis * t/(1.0+.58*t);
		p.y -= t*t*5.2;
		size = vec2(.7+seed.y*3.1+t*1.7, length(p)*1.3);
		p *= .65;
		axis = p;
		fade = smoothstep(.0,.11,t) * (1.0-smoothstep(.38, water ? 2.05 : 1.2,t));
	} else {
		group = 4.0;
		t = max(0.0,t-seed.x*.16);
		axis = dir * (9.0+seed.z*45.0) + vec3(0.0,5.0+seed.y*32.0,0.0);
		p = axis * t/(1.0+.48*t);
		p.y -= 9.0*t*t;
		axis.y -= 18.0*t*(1.0+.48*t);
		size = vec2(.05+.13*seed.x, .28+seed.z*2.2);
		fade = smoothstep(0.0,.07,t) * (1.0-smoothstep(.5, 1.1 + seed.y,t));
	}
	vec3 center = (VIEW_MATRIX * MODEL_MATRIX * vec4(p,1.0)).xyz;
	vec2 up = group < 3.0 ? vec2(0,1) : normalize((VIEW_MATRIX * vec4(axis,0)).xy + vec2(.0001));
	// Let the smoke thin out in place instead of collapsing into points.
	float extent = group == 2.0 ? smoothstep(.0,.13,fade) : fade;
	center.xy += mat2(vec2(up.y,-up.x),up) * (VERTEX.xy * size * extent);
	VERTEX = center;
}

float turbulence(vec2 p) {
	vec2 uv = p*.009 + seed.xy;
	return dot(vec4(texture(field,uv).r, texture(field,uv*2.13).g,
		texture(field,uv*4.5).r, texture(field,uv*10.1).b),vec4(.48,.28,.16,.08));
}

void fragment() {
	vec2 q = UV*2.0-1.0;
	float r = length(q);
	vec3 color;
	float alpha;
	vec3 foam = mix(vec3(.79,.89,.98),vec3(.11,.18,.27),night);
	vec3 dust = mix(vec3(.42,.27,.15),vec3(.075,.047,.03),night);
	if (group == 0.0) {
		float lace = turbulence(q*12.0 + age*.37);
		float wave = r + .14*(turbulence(q*5.0)-.5) + .09*(lace-.5);
		float edge = 1.0-smoothstep(.012,.065,abs(wave-.86));
		color = water ? foam : dust;
		alpha = edge * (water ? .78 : .33) * smoothstep(.28,.65,lace);
		if (water) {
			alpha += (1.0-smoothstep(.4,.86,r))*smoothstep(.48,.72,lace)*.70;
			alpha += .23 * (1.0-smoothstep(.0,.08,abs(wave-.72))) * lace;
		}
	} else if (group < 3.0) {
		vec2 uv = q + vec2(seed.z*phase*.23,age*.62);
		float n = turbulence(uv) * .67 + turbulence(uv*2.7-vec2(0.0,phase*.57))*.33;
		float density = 1.0-r + (n-.5)*1.2;
		alpha = smoothstep(.02,.59,density) * (1.0-smoothstep(.78,1.0,r));
		if (group == 1.0) {
			color = (water ? foam : dust) * (.53+n-.23*q.y);
		} else {
			float heat = .65 + .52*density + (n-.5)*2.36 - phase*(.79+seed.z*.38);
			vec3 coal = vec3(.024,.022,.023) * (.42+n*1.7) + vec3(.095,.091,.088)*max(0.0,-q.y)*n;
			vec3 smoke = mix(coal,foam*(.49+n*.5),water ? smoothstep(.5,1.8,phase) : .0);
			vec3 fire = mix(vec3(.53,.025,.002),vec3(3.2,.49,.015),smoothstep(.12,.77,heat));
			fire += vec3(3.0,3.1,1.1)*smoothstep(.91,1.48,heat);
			color = mix(smoke, fire, smoothstep(.0,.36,heat));
		}
	} else if (group == 3.0) {
		float n = turbulence(q*vec2(1.0,3.5)+vec2(0.0,age));
		float width = .77-.27*q.y+(n-.5)*1.4;
		alpha = (1.0-smoothstep(.05,1.0,abs(q.x)/max(.04,width))) * (1.0-smoothstep(.56,1.0,abs(q.y)));
		alpha *= smoothstep(.15,.64,n) * (water ? .91 : .6);
		color = (water ? foam : dust*.46) * (.52+n);
	} else {
		alpha = 1.0-smoothstep(.17,1.0,r);
		color = water ? foam*1.65 : mix(vec3(6.0,1.6,.18), vec3(.023),step(.74,seed.x));
	}
	ALBEDO = color;
	ALPHA = clamp(alpha*fade,0.0,1.0);
}
