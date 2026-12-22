shader_type spatial;
render_mode ambient_light_disabled, cull_disabled, specular_disabled;

uniform sampler2D field : repeat_enable, filter_linear_mipmap;
uniform sampler2D shore_photo : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D south : filter_linear, repeat_disable;
uniform vec2 regional_map = vec2(0.0);
uniform vec3 sun;
uniform float night;
uniform float flash;
// One turns the sea into a sheltered river: no surf, short ripples, silt.
uniform float river = 0.0;
// The same shelter mapped over the region, for a port behind ocean beaches.
uniform sampler2D havens : filter_linear, repeat_disable, hint_default_black;
#include "res://sky/horizon.gdshaderinc"
varying vec3 world;
#include "res://sky/cover.gdshaderinc"
#include "res://scenery/harbor/swell.gdshaderinc"
#include "res://scenery/relief/height.gdshaderinc"
#include "res://scenery/harbor/reflection.gdshaderinc"

bool in_bay(vec2 map) {
	if (regional_map.x > 0.0) { return all(greaterThan(map, vec2(0.0))) && all(lessThan(map, regional_map)); }
	return min(min(map.x,map.y),min(span-map.x,1.4*span-map.y)) > 0.0;
}

float coast_height(vec2 map) {
	if (regional_map.x > 0.0) {
		vec2 rg = textureLod(relief, map / regional_map, 0.0).rg;
		return dot(rg, vec2(256.0,1.0))*(255.0/16.0)-16.0;
	}
	return elevation(map);
}

float bed(vec2 map) {
	if (regional_map.x > 0.0) { return coast_height(map); }
	if (map.y < span) { return elevation(map); }
	vec2 uv = vec2(map.x/span,(map.y/span-1.0)*2.5);
	return dot(textureLod(south,uv,0.0).rg,vec2(256.0,1.0))*(255.0/16.0)-16.0;
}

float port(vec2 map) {
	vec2 whole = regional_map.x > 0.0 ? regional_map : span * vec2(1.0, 1.4);
	return in_bay(map) ? textureLod(havens, map / whole, 0.0).r : 0.0;
}

float front(float depth) {
	return depth*1.52 + sea_time*1.54;
}

void vertex() {
	// Concentrate the finite grid under the camera; evaluate the phase in
	// world space, not on the moving grid, to avoid dragging waves along.
	vec2 u = VERTEX.xz / 70000.0;
	vec2 warp = u*u*u;
	VERTEX.xz = CAMERA_POSITION_WORLD.xz - MODEL_MATRIX[3].xz + 520.0*u + 69480.0*sign(u)*warp*warp;
	world = VERTEX + MODEL_MATRIX[3].xyz;
	VERTEX.y = surface_height(world.xz, CAMERA_POSITION_WORLD);
	vec2 map = world.xz + gate_uv * span;
	if (quality > 0 && in_bay(map) && length(world.xz-CAMERA_POSITION_WORLD.xz)<940.0) {
		float depth = -bed(map);
		float crest = smoothstep(0.35,1.0,cos(front(depth)));
		VERTEX.y += (1.0 - max(river, port(map))) * crest * smoothstep(0.0,2.0,depth) * (1.0-smoothstep(3.0,9.0,depth))
				* (0.46+0.35*storm);
	}
	world.y = VERTEX.y;
}

vec2 ripple(vec2 p) {
	return texture(field, p).rb - 0.5;
}

// Intersect the reflected ray with the plane of the span, including the
// tower crossbars and suspension cable. No second camera or screen copy.
float bridge(vec3 p, vec3 ray) {
	vec2 axis = vec2(0.995004, -0.099833);
	float dx = dot(ray.xz, axis);
	if (abs(dx) < 0.001) { return 0.0; }
	float t = -dot(p.xz, axis) / dx;
	if (t < 0.0 || t > 3800.0) { return 0.0; }
	vec3 hit = p + t * ray;
	float d = abs(dot(hit.xz, vec2(-axis.y,axis.x)));
	float y = hit.y;
	float steel = abs(y-68.0) - 6.0;
	float cable = 82.0 + 140.0 * pow(min(1.0,d/640.0),2.0);
	if (d < 640.0) { steel = min(steel,abs(y-cable)-1.9); }
	if (abs(d-640.0) < 12.0 && y > 0.0 && y < 225.0) {
		steel = min(steel, min(abs(d-640.0)-6.5, abs(mod(y,32.0)-16.0)-5.0));
	}
	return (1.0-smoothstep(0.0,2.0,steel)) * (1.0-smoothstep(980.0,1520.0,d));
}

// Keep the first visible ridge in the troughs. Sample its actual aerial
// color rather than painting every reflection with the same silhouette.
vec4 hills(vec2 map, vec3 ray) {
	float t = 34.0;
	float previous = 0.0;
	int count = quality == 2 ? 10 : 6;
	for (int i = 0; i < count; i++) {
		float rise = t * max(0.0, ray.y);
		float delta = coast_height(map + ray.xz * t) - rise;
		if (delta > 0.0) {
			for (int j = 0; j < 3; j++) {
				float mid = 0.5 * (previous + t);
				if (coast_height(map + ray.xz * mid) > mid * max(0.0, ray.y)) {
					t = mid;
				} else {
					previous = mid;
				}
			}
			vec2 uv = (map + ray.xz * t) / (regional_map.x > 0.0 ? regional_map : vec2(span));
			vec3 land = textureLod(shore_photo, uv, 0.5 + t * 0.0007).rgb;
			vec3 haze = vec3(0.13, 0.17, 0.21);
			land = mix(land, haze, smoothstep(150.0, 3200.0, t));
			return vec4(land, smoothstep(0.0, 0.03 * t, delta));
		}
		previous = t;
		t *= quality == 2 ? 1.65 : 2.34;
	}
	return vec4(0.0);
}

void fragment() {
	vec3 view = normalize(CAMERA_POSITION_WORLD - world);
	vec2 p = world.xz;
	vec2 wind = vec2(sea_time*0.009, sea_time*0.003);
	vec2 drift = ripple(p/34000.0 - wind*0.04);
	vec2 flow = tidal_flow(p);
	vec2 stream = p + drift*47.0;
	float tide = texture(field, stream/vec2(46000.0,12500.0) - wind*0.013).b;
	// Phase-blend two advected samples so the flow can turn without
	// accumulating a permanent shear after a long flight.
	float phase = fract(sea_time / 36.0);
	vec2 channel = normalize(flow);
	vec2 eddy = vec2(dot(stream,channel),dot(stream,vec2(-channel.y,channel.x)));
	vec2 offset = vec2(36.0*length(flow),0.0);
	vec2 scale = vec2(18000.0,1800.0);
	float streak = mix(ripple((eddy-offset*phase)/scale).y,
			ripple((eddy-offset*fract(phase+0.5))/scale).y,abs(phase*2.0-1.0));
	tide = clamp(tide+streak*0.31,0.0,1.0);
	vec2 chop = ripple(p/vec2(730.0,1600.0) + wind);
	vec2 slope = chop*0.13;
	slope += ripple(p/vec2(200.0,420.0) - wind*1.6)*0.20;
	slope += ripple(p/vec2(55.0,96.0) + wind*3.0)*0.31;
	if (quality == 2) {
		slope += ripple(p/vec2(32.0,41.0) - wind*4.5)*0.23;
	}
	slope += ripple(stream/vec2(3800.0,5900.0) + wind*0.25)*0.052;
	slope *= (0.49 + tide*0.74 + 0.38*storm) * mix(1.0, 0.5, river);
	vec3 sea = swell(p);
	float range_m = length(p - CAMERA_POSITION_WORLD.xz);
	float resolved = 1.0 - smoothstep(720.0, 4100.0, range_m);
	slope -= sea.xz * resolved;
	vec3 n = normalize(vec3(slope.x,1.0,slope.y));
	vec3 r = reflect(-view,n);
	float fresnel = 0.044 + 0.91*pow(1.0-clamp(dot(view,n),0.0,1.0),4.0);
	float facing = max(dot(r,sun),0.0);
	vec3 sky = mix(vec3(0.55,0.72,0.9),vec3(0.09,0.29,0.58),smoothstep(0.0,0.55,r.y));
	float dusk = (1.0-smoothstep(0.08,0.32,sun.y))*(1.0-night);
	vec3 light = mix(vec3(1.0,0.95,0.86),vec3(1.0,0.46,0.16),dusk);
	sky = mix(sky, vec3(0.79,0.37,0.23),dusk*pow(facing,4.0));
	float foam = 0.0;
	float shoal = 0.0;
	float haven = span > 0.0 ? port(p + gate_uv * span) : 0.0;
	float shelter = max(river, haven);
	vec4 coast_color = vec4(0.0);
	float shadow = 0.0;
	float steel = 0.0;
	float span_shadow = 0.0;
	vec4 ship = vec4(0.0);
	vec3 ray = reflect(-view, normalize(vec3(slope.x*0.33,1.0,slope.y*0.33)));
	if (span > 0.0) {
		vec2 map = p + gate_uv * span;
		if (in_bay(map)) {
			float depth = -bed(map);
			shoal = 1.0-smoothstep(0.0,16.0,depth);
			// Approximate distance to dry ground from local seabed grade.
			if (depth < 12.0) {
				vec2 d = vec2(24.0,0.0);
				vec2 grad = vec2(bed(map+d.xy)-bed(map-d.xy),bed(map+d.yx)-bed(map-d.yx));
				float coast = length(grad);
				float beach = max(0.0, depth)*40.0/max(2.0,coast);
				float edge = beach + 3.3*chop.x + 5.0*drift.x;
				float crest = cos(front(depth)+chop.x*0.74+drift.x*1.67);
				float breaker = smoothstep(0.45,0.87,crest);
				float swash = 1.0-smoothstep(1.0,11.0,edge);
				float froth = smoothstep(-0.74,0.26,chop.y+streak*0.52);
				foam = (1.0-smoothstep(15.0,62.0,edge)) * (0.18+0.92*breaker+swash) * froth;
				if (quality > 0) {
					// Advect the lace left behind the breaker back down the beach.
					vec2 normal = grad / max(coast, 0.001);
					vec2 wash = p + normal * (2.8 * sin(sea_time * 0.93) + 2.5 * chop.x);
					vec2 bubbles = textureLod(field, wash / 64.0, 0.0).rb;
					float remnants = smoothstep(0.39, 0.67, bubbles.r + 0.31 * chop.x);
					float runup = 1.0 - smoothstep(4.0, 15.0, edge + 6.0 * bubbles.g);
					float rim = smoothstep(0.74, 0.98, crest + bubbles.g * 0.15);
					foam *= 0.42 + 0.43 * remnants;
					foam += (remnants * (0.24 + 0.38 * rim) + 0.28 * runup) *
							(1.0 - smoothstep(10.0, 43.0, edge));
				}
				// Incoming sets push a bright wet edge up the beach. The
				// broader, ragged trail drains away between successive sets.
				float reach = 4.5 + 2.8 * sin(front(depth)) + 3.6 * storm + 4.5 * sea.y;
				float line = edge - reach;
				float curl = 1.0 - smoothstep(0.5, 2.9, abs(line));
				float lace = 1.0 - smoothstep(0.0, 19.0, max(0.0, line));
				foam += 0.59 * curl + lace * smoothstep(0.04, 0.43, chop.x + chop.y) * 0.48;
				foam *= smoothstep(0.22,1.1,coast);
			}
			if (quality > 0 && ray.y < 0.48 && map.y < span) {
				coast_color = hills(map,ray);
				shadow = coast_color.a * (1.0 - smoothstep(0.34,0.48,ray.y));
			}
			if (regional_map.x == 0.0) { steel = bridge(world,ray); }
			if (regional_map.x == 0.0 && p.x > 4500.0 && abs(p.y-1500.0)<5400.0) {
				span_shadow = bay_bridge(world,ray,vec2(7740.0,3700.0),vec2(0.6502,-0.7598),3290.0,true);
				span_shadow = max(span_shadow,bay_bridge(world,ray,vec2(10230.0,760.0),
						vec2(0.8206,-0.5716),682.0,false));
			}
		}
	}
	// Project the wave-reflected sightline into the moving low deck.
	// Use its low frequencies: capillary waves smear out the fine detail.
	if (quality > 0 && ray.y > 0.085) {
		float cloud = (1.0 - cloud_light(world, ray, cloud_time)) / 0.41;
		vec3 vapor = mix(vec3(0.88, 0.91, 0.95), light, dusk);
		vapor = mix(vapor, vec3(0.16, 0.18, 0.23), storm);
		sky = mix(sky, vapor, cloud * smoothstep(0.085, 0.22, ray.y) * 0.85);
	}
	foam *= 1.0 - shelter;
	shoal *= 1.0 - shelter;
	sky = mix(sky, coast_color.rgb, shadow * 0.92);
	sky = mix(sky, vec3(0.46,0.072,0.033), steel);
	sky = mix(sky, sky * vec3(0.024,0.06,0.14),night);
	if (span > 0.0 && ray.y>0.0) {
		if (regional_map.x == 0.0) { sky = city(sky,world,ray,night); }
		sky = mix(sky,mix(vec3(0.17,0.21,0.26),vec3(0.02,0.05,0.11),night),span_shadow);
		ship = shipping(world,ray,night);
		sky = mix(sky,ship.rgb,ship.a);
		shadow = max(shadow,max(span_shadow,ship.a));
	}
	if (quality > 0 && aircraft_tip.x > 0.0 && ray.y > 0.0) {
		float plane = aircraft_reflection(world, ray);
		vec3 belly = vec3(0.065, 0.082, 0.105) * mix(1.0, 0.055, night);
		sky = mix(sky, belly, plane);
		shadow = max(shadow, plane);
		ship.a *= 1.0 - plane;
	}
	float glint = pow(facing,3400.0)*5.0 + pow(facing,170.0)*0.37 + pow(facing,12.0)*fresnel;
	vec3 highlight = light * glint * (1.0-max(steel,shadow)) * mix(1.0,0.28,night);
	vec3 water = mix(vec3(0.004,0.04,0.074),vec3(0.014,0.16,0.175),tide);
	water = mix(water, vec3(0.016,0.186,0.183), shoal);
	water = mix(water, vec3(0.078,0.234,0.184), shoal*shoal*shoal);
	water = mix(water, mix(vec3(0.195,0.232,0.172), vec3(0.250,0.284,0.205), tide), river);
	water = mix(water, mix(vec3(0.112, 0.160, 0.158), vec3(0.176, 0.226, 0.200), tide), haven);
	water *= (0.78+0.52*texture(field, p/179000.0+wind*0.02).b)*mix(1.0,0.094,night);
	vec3 froth = mix(vec3(0.74,0.86,0.86), vec3(0.044,0.078,0.122), night);
	ALBEDO = mix(mix(water,sky,fresnel) + highlight, froth, clamp(foam,0.0,1.0));
	ALBEDO *= cloud_light(world, sun, cloud_time);
	ALBEDO *= 1.0-0.63*storm;
	ALBEDO += flash*vec3(0.17,0.24,0.46)*fresnel;
	EMISSION = night * (ALBEDO * 0.6 + vec3(0.33,0.092,0.015) * steel * fresnel);
	// Reflected light is already lit. Retain a little of its radiance
	// even on water lying in shadow, without lighting up the surf.
	if (quality > 0) {
		EMISSION += sky * fresnel * (1.0 - clamp(foam, 0.0, 1.0))
				* (1.0 - storm * 0.72) * (1.0 - night) * 0.23;
	}
	EMISSION += ship.rgb * (0.32*ship.a*fresnel*(1.0-0.7*storm));
	// Even between showers fog can be translucent at the far plane.
	// Fade reflections before the built-in fog adds its sunlight.
	float horizon = horizon_haze(range_m);
	ALBEDO *= 1.0-horizon;
	EMISSION = mix(EMISSION,distance_haze,horizon);
}

void light() {
	// The shadow floor belongs to sunlight only. Applying it to local lights
	// reveals Forward+ tile boundaries even where attenuation reaches zero.
	if (LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += ALBEDO * (0.32 + 0.68 * ATTENUATION);
	} else {
		DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * max(dot(NORMAL, LIGHT), 0.0) / PI;
	}
}
