shader_type spatial;

uniform sampler2D field : repeat_enable, filter_linear;
uniform vec3 sun = vec3(0.0);
uniform sampler2D bay : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D south : source_color, filter_linear_mipmap, repeat_disable;
uniform vec2 gate_uv;
uniform float map_span = 0.0;
#include "res://sky/clouds.gdshaderinc"

varying vec3 world;
uniform float opening = 0.0;
uniform vec2 hinge;


void vertex() {
	// Some exports batch the running lights into the same glass surface.
	if (opening > 0.0 && abs(VERTEX.x) < 0.7 && VERTEX.z < -1.0) {
		float c = cos(opening), s = sin(opening);
		mat2 lift = mat2(vec2(c,s),vec2(-s,c));
		VERTEX.yz = hinge + lift * (VERTEX.yz - hinge);
		NORMAL.yz = lift * NORMAL.yz;
	}
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

// Project the actual flight map onto the lower hemisphere. Fade the
// footprint into haze as the ray approaches the horizon or leaves the map.
vec3 landscape(vec3 ray) {
	vec2 point = world.xz + ray.xz * max(world.y, 0.0) / max(-ray.y, 0.025);
	vec2 uv = gate_uv + point / map_span;
	vec2 edge = min(uv, vec2(1.0, 1.4) - uv);
	vec3 land = texture(bay, uv).rgb;
	vec3 peninsula = texture(south, vec2(uv.x, (uv.y-1.0)*2.5)).rgb;
	land = mix(land, peninsula, smoothstep(0.998, 1.002, uv.y));
	return mix(vec3(0.065,0.12,0.17), land, smoothstep(0.0,0.035,min(edge.x,edge.y)));
}

// Only two samples of the sky's moving density field: no second sky pass.
float reflection_cloud(vec3 ray, bool high) {
	float dy = (high ? 4.65 : 1.93) - world.y * 0.001;
	float t = dy / (abs(ray.y) < 0.001 ? 0.001 : ray.y);
	if (t < 0.0 || t > 32.0) { return 0.0; }
	vec3 wind = high ? vec3(0.027,0.0,0.011) : vec3(0.013,0.0,0.0);
	vec3 p = world * 0.001 + ray*t + wind*drift;
	return smoothstep(0.0, 1.6, cloud(p,high,false)) * (1.0 - smoothstep(14.0,32.0,t));
}

void fragment() {
	float rim = pow(1.0-clamp(dot(NORMAL,VIEW),0.0,1.0),2.1);
	vec3 ray = mat3(INV_VIEW_MATRIX) * reflect(-VIEW,NORMAL);
	float horizon = smoothstep(-0.15,0.18,ray.y);
	ALBEDO = mix(vec3(0.16,0.072,0.019),vec3(0.34,0.215,0.094), horizon);
	ALBEDO = mix(ALBEDO, vec3(0.67,0.36,0.092), rim);
	if (map_span > 0.0) {
		float blue = smoothstep(0.04,0.4,sun.y);
		vec3 light = mix(vec3(1.0,0.43,0.18), vec3(1.0,0.95,0.86), blue);
		vec3 sky = mix(light * 0.63, vec3(0.092,0.25,0.49), smoothstep(0.0,0.52,ray.y));
		vec3 view = mix(landscape(ray), sky, smoothstep(-0.18,0.0,ray.y));
		float cloud_mask = max(reflection_cloud(ray,false), reflection_cloud(ray,true));
		view = mix(view, light * 1.35, cloud_mask);
		float alignment = clamp(dot(ray,sun),0.0,1.0);
		view += light*(1.9*pow(alignment,92.0)+16.0*pow(alignment,2200.0))*(1.0-cloud_mask);
		EMISSION = view * (0.50+rim) * (1.0-0.92*night) * (1.0-0.72*storm);
	}
	METALLIC = 0.31;
	ROUGHNESS = 0.092;
	CLEARCOAT = 0.85;
	CLEARCOAT_ROUGHNESS = 0.08;
	ALPHA = 0.22 + 0.52*rim;
}
