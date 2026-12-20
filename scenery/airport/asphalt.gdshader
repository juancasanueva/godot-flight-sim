shader_type spatial;
uniform float span;
uniform bool taxi;
uniform bool apron = false;
uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
uniform float night;
uniform float wetness;
uniform vec3 contact;
varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
}

// Project the mirrored bulbs (37 cm below the plane), then broaden their
// footprints along the runway to suggest ripples in shallow standing water.
vec3 reflections(vec2 m, vec3 ray, float breakup) {
	if (apron || (taxi && span < 100.0)) { return vec3(0.0); }
	vec2 reflected = m + ray.xz*0.37/max(-ray.y,0.5);
	float along = reflected.y+0.5*span;
	float dx = taxi ? reflected.x : abs(reflected.x)-30.0;
	float dy = mod(along-10.0+19.5,39.0)-19.5;
	vec3 lamps = taxi ? vec3(0.09,0.53,1.0) : vec3(1.0,0.84,0.56);
	lamps *= exp(-dx*dx*0.87-abs(dy)*0.23)*step(-5.0,along)*step(along,span);
	if (!taxi) {
		float d = mod(reflected.x+1.5,3.0)-1.5;
		vec3 ends = along < span*0.5 ? vec3(0.15,1.0,0.46) : vec3(1.0,0.11,0.04);
		lamps += ends*exp(-abs(min(along,span-along))*0.17-2.0*d*d)*step(abs(reflected.x),28.0);
	}
	return lamps*breakup;
}

void fragment() {
	vec2 m = (UV-0.5)*vec2(taxi?22.0:61.0,span);
	float x = abs(m.x);
	float y = span*0.5-abs(m.y);
	float texture_grain = texture(grain,m*0.02).b-0.5;
	float panel = step(0.984,fract(m.y/6.0))*0.041;
	vec3 asphalt = vec3(0.133,0.141,0.152) + texture_grain*0.075 - panel;
	float aa = max(fwidth(m.x),0.015);
	if (apron) {
		vec2 slab = fract(world.xz / 8.0);
		float joint = step(0.988, max(slab.x,slab.y));
		ALBEDO = vec3(0.29,0.29,0.27) + (texture(grain,world.xz*0.02).b-0.5)*0.085 - joint*0.05;
	} else if (taxi) {
		float stripe = 1.0-smoothstep(0.12,0.12+aa,x);
		ALBEDO = mix(asphalt*1.35,vec3(0.98,0.56,0.055),stripe);
	} else {
		float rubber = exp(-0.15*(x-3.5)*(x-3.5)) * exp(-abs(y-365.0)*0.004);
		asphalt *= 1.0-0.57*rubber;
		float line = 1.0-smoothstep(0.49,0.49+aa,x);
		line *= step(24.0,mod(y,60.0))*step(82.0,y);
		line = max(line,1.0-smoothstep(0.4,0.4+aa,abs(x-29.0)));
		if (y>7.0 && y<44.0 && x<26.0) {
			line = max(line,step(1.38,mod(x,3.3)));
		}
		if (y>110.0 && y<780.0 && mod(y-110.0,150.0)<25.0 && x>9.0 && x<16.0) {
			line = max(line,step(0.8,mod(x,2.4)));
		}
		if (y>300.0 && y<348.0 && abs(x-12.0)<4.0) { line = 1.0; }
		ALBEDO = mix(asphalt,vec3(0.87,0.86,0.78),line);
	}
	EMISSION = ALBEDO * night * 0.075;
	ROUGHNESS = 0.86;
	if (wetness > 0.0) {
		float pool = texture(grain,m*vec2(0.0011,0.0007)).b + texture_grain*0.27;
		float water = min(1.0,wetness*1.56)*(0.55+0.45*smoothstep(0.45,0.58,pool));
		ALBEDO *= 1.0-0.62*water;
		ROUGHNESS = mix(0.61,0.085,water);
		vec3 ray = transpose(mat3(MODEL_MATRIX))*(world-CAMERA_POSITION_WORLD);
		EMISSION += reflections(m,ray,max(0.0,1.0+texture_grain*2.7))*water*1.75;
	}
	if (contact.y > 0.0) {
		vec2 gap = (world.xz-contact.xz)*vec2(0.18,0.27);
		float occlusion = exp(-dot(gap,gap))*exp(-max(0.0,contact.y-world.y-2.0)*0.32);
		AO = 1.0-occlusion*0.88;
		ALBEDO *= 1.0-occlusion*0.54;
	}
}
