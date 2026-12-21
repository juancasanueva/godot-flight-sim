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

// A pair of main-gear tires per cell, staggered along the strip so that
// neighbouring wheels don't all touch down on the same transverse line.
float skid_pair(vec2 p, float seed, float pixel) {
	float lane = floor(p.x);
	float along = p.y + fract(lane * 0.618 + seed);
	vec3 r = fract(vec3(lane, floor(along), seed) * vec3(0.1031, 0.1137, 0.0973));
	r += dot(r, r.yzx + 33.33);
	r = fract((r.xxy + r.yzz) * r.zyx);
	float t = fract(along);
	float start = 0.02 + r.y * 0.23;
	float deposit = smoothstep(start, start + 0.035, t)
			* (1.0 - smoothstep(start + 0.12, 0.58 + 0.41 * r.z, t));
	float axle = fract(p.x) - 0.5 + (r.x - 0.5) * 0.27 + (t - 0.5) * (r.z - 0.5) * 0.28;
	float tire = abs(abs(axle) - 0.175);
	float width = mix(0.068, 0.115, r.y) * (1.0 - 0.35 * t);
	float edge = 0.035 + pixel * 0.5;
	return (1.0 - smoothstep(width - edge, width + edge, tire)) * deposit * (0.55 + 0.45 * r.x);
}

float runway_wear(float lateral, float from_end, float seed) {
	float scale = mix(0.61, 1.0, smoothstep(800.0, 2100.0, span));
	float x = lateral / scale;
	float pixel = fwidth(x);
	float peak = min(355.0, span * 0.19);
	float progress = from_end / peak;
	float zone = smoothstep(0.0, 0.77, (from_end - 52.0) / peak)
			* exp(-max(progress - 1.0, 0.0) * 1.05);
	float gear = abs(x) - 3.65;
	float buildup = exp(-0.105 * gear * gear);
	vec2 p = vec2(x, from_end / scale);
	float streaks = texture(grain, p * vec2(0.023, 0.00072)).b - 0.5;
	float detail = (1.0 - smoothstep(0.13, 0.65, pixel))
			* (1.0 - smoothstep(0.42, 0.5, from_end / span));
	// Six staggered passes leave overlapping tire pairs. Blend to their
	// mean coverage at distance instead of carrying subpixel lines.
	float coverage = 0.68;
	if (detail > 0.0 && abs(x) < 9.0 && zone > 0.01) {
		float tracks = skid_pair(p / vec2(1.85, 104.0), seed, pixel / 1.85)
				+ skid_pair(p / vec2(1.64, 69.0) + 0.37, seed + 9.1, pixel / 1.64)
				+ skid_pair(p / vec2(2.1, 183.0) - 0.24, seed + 4.7, pixel / 2.1)
				+ skid_pair(p / vec2(1.48, 86.0) + 0.16, seed + 15.3, pixel / 1.48)
				+ skid_pair(p / vec2(1.96, 142.0) - 0.43, seed + 24.6, pixel / 1.96)
				+ skid_pair(p / vec2(1.72, 54.0) + 0.59, seed + 31.2, pixel / 1.72);
		coverage = mix(coverage, tracks, detail);
	}
	float rubber = 0.42 * buildup + (0.17 + 0.33 * buildup) * coverage;
	rubber *= (1.0 - smoothstep(6.0, 9.0, abs(x))) * zone;
	return min(0.94, min(0.87, rubber) * (1.0 + 0.62 * streaks));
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
		// Paint uses a standard 61 m layout; tire widths use actual metres.
		float lateral = dot(world - MODEL_MATRIX[3].xyz, MODEL_MATRIX[0].xyz);
		float seed = fract(dot(MODEL_MATRIX[3].xz, vec2(0.0137, 0.0213))) * 71.0 + sign(m.y) * 13.0;
		asphalt *= 1.0 - runway_wear(lateral, y, seed);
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
