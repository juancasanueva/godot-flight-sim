shader_type spatial;
render_mode ambient_light_disabled, cull_disabled, specular_disabled;

uniform sampler2D field : repeat_enable, filter_linear_mipmap;
uniform vec3 sun;
uniform float night;
uniform float storm;
uniform float flash;
varying vec3 world;
#include "res://sky/cover.gdshaderinc"
#include "res://scenery/harbor/swell.gdshaderinc"
#include "res://scenery/relief/height.gdshaderinc"

void vertex() {
	// Concentrate the finite grid under the camera; evaluate the phase in
	// world space, not on the moving grid, to avoid dragging waves along.
	vec2 u = VERTEX.xz / 70000.0;
	vec2 warp = u*u*u;
	VERTEX.xz = CAMERA_POSITION_WORLD.xz + 520.0*u + 69480.0*sign(u)*warp*warp;
	VERTEX.y = swell(VERTEX.xz, CAMERA_POSITION_WORLD, TIME).y;
	world = VERTEX;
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

// A short heightfield trace catches broad silhouettes, not individual trees.
float hills(vec2 map, vec3 ray) {
	float hit = 0.0;
	float t = 68.0;
	for (int i=0; i<5; i++) {
		float height = elevation(map + ray.xz*t) - t * max(0.0,ray.y);
		hit = max(hit, smoothstep(0.0, 0.04*t, height));
		t *= 2.26;
	}
	return hit;
}

void fragment() {
	vec3 view = normalize(CAMERA_POSITION_WORLD - world);
	vec2 p = world.xz;
	vec2 wind = vec2(TIME*0.009, TIME*0.003);
	vec2 drift = ripple(p/34000.0 - wind*0.04);
	vec2 stream = p + drift*47.0;
	float tide = texture(field, stream/vec2(46000.0,12500.0) - wind*0.013).b;
	vec2 chop = ripple(p/vec2(730.0,1600.0) + wind);
	vec2 slope = chop*0.13;
	slope += ripple(p/vec2(200.0,420.0) - wind*1.6)*0.20;
	slope += ripple(p/vec2(55.0,96.0) + wind*3.0)*0.31;
	slope += ripple(stream/vec2(3800.0,5900.0) + wind*0.25)*0.052;
	slope *= 0.60 + tide*0.74;
	slope -= swell(p, CAMERA_POSITION_WORLD, TIME).xz;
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
	float shadow = 0.0;
	float steel = 0.0;
	if (span > 0.0) {
		vec2 map = p + gate_uv * span;
		float depth = world.y - elevation(map);
		if (min(min(map.x,map.y),span-max(map.x,map.y)) > 0.0) {
			shoal = 1.0-smoothstep(0.0,12.0,depth);
			// Approximate distance to dry ground from local seabed grade.
			if (depth < 12.0) {
				vec2 d = vec2(24.0,0.0);
				vec2 grad = vec2(elevation(map+d.xy)-elevation(map-d.xy),
						elevation(map+d.yx)-elevation(map-d.yx));
				float coast = length(grad);
				float beach = max(0.0, depth)*40.0/max(2.0,coast);
				float edge = beach + 3.3*chop.x + 5.0*drift.x;
				float breaker = 0.5+0.5*cos(edge*0.53+TIME*1.39);
				foam = (1.0-smoothstep(4.0,32.0,edge)) * (0.41+0.69*breaker+chop.y);
				foam *= smoothstep(0.22,1.1,coast);
			}
			vec3 ray = reflect(-view, normalize(vec3(slope.x*0.55,1.0,slope.y*0.55)));
			if (ray.y < 0.48) { shadow = hills(map,ray) * (1.0 - smoothstep(0.34,0.48,ray.y)); }
			steel = bridge(world,ray);
		}
	}
	sky = mix(sky, vec3(0.084,0.095,0.074), shadow*0.9);
	sky = mix(sky, vec3(0.46,0.072,0.033), steel);
	sky = mix(sky, sky * vec3(0.024,0.06,0.14),night);
	float glint = pow(facing,3400.0)*5.0 + pow(facing,170.0)*0.37 + pow(facing,12.0)*fresnel;
	vec3 highlight = light * glint * (1.0-max(steel,shadow)) * mix(1.0,0.28,night);
	vec3 water = mix(vec3(0.004,0.04,0.074),vec3(0.014,0.16,0.175),tide);
	water = mix(water, vec3(0.029,0.21,0.197), shoal * 0.75);
	water *= (0.78+0.52*texture(field, p/179000.0+wind*0.02).b)*mix(1.0,0.094,night);
	vec3 froth = mix(vec3(0.74,0.86,0.86), vec3(0.044,0.078,0.122), night);
	ALBEDO = mix(mix(water,sky,fresnel) + highlight, froth, clamp(foam,0.0,1.0));
	ALBEDO *= cloud_light(world, sun, TIME);
	ALBEDO *= 1.0-0.63*storm;
	ALBEDO += flash*vec3(0.17,0.24,0.46)*fresnel;
	EMISSION = night * (ALBEDO * 0.6 + vec3(0.33,0.092,0.015) * steel * fresnel);
}

void light() {
	DIFFUSE_LIGHT += ALBEDO * (0.32 + 0.68 * ATTENUATION);
}
