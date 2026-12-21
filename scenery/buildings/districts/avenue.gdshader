shader_type spatial;
uniform float wetness = 0.0;
uniform float night = 0.0;
uniform sampler2D field : repeat_enable, filter_linear;
#include "res://sky/cover.gdshaderinc"
#include "res://scenery/lights/streets.gdshaderinc"
#include "res://scenery/relief/road_height.gdshaderinc"

// Lateral distance to centre line and metres to the closest junction.
varying vec2 block;
varying vec4 road_surface;
varying vec3 eye;
varying float road_length;
instance uniform bool furniture = false;
uniform float furniture_range = 750.0;

void vertex() {
	if (furniture) {
		vec3 anchor = MODEL_MATRIX[3].xyz;
		anchor.y += elevation(anchor.xz + gate_uv * span);
		float d = distance(MAIN_CAM_INV_VIEW_MATRIX[3].xyz, anchor);
		VERTEX *= 1.0 - smoothstep(furniture_range*0.68, furniture_range, d);
	}
	float span_z = length(MODEL_MATRIX[2].xyz);
	road_length = span_z;
	block = vec2(VERTEX.x, (0.5 + VERTEX.z) * span_z);
	vec2 p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
	float base = road_height(p, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
	VERTEX.y += base + 0.19;
	if (span_z > 5.0) {
		// Lower one overlap in the intersection, not the parked cars.
		VERTEX.y -= 0.04 * abs(MODEL_MATRIX[0].x);
		float end = min(block.y, span_z - block.y);
		VERTEX.y += 0.14 * step(6.0, abs(VERTEX.x)) * smoothstep(8.5, 13.0, end);
		road_surface = vec4(p.x, VERTEX.y, p.y, VERTEX.y - base);
		vec3 view = MAIN_CAM_INV_VIEW_MATRIX[3].xyz - (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		eye = vec3(dot(view, MODEL_MATRIX[0].xyz), view.y, dot(view, MODEL_MATRIX[2].xyz)/span_z);
	} else {
		block.y = -1.0;
		road_surface = vec4(0.0);
		eye = vec3(0.0);
	}
}

void fragment() {
	DEPTH = FRAGCOORD.z;
	vec3 n = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	NORMAL = dot(n, VIEW) < 0.0 ? -n : n;
	ROUGHNESS = 0.52;
	ALBEDO = COLOR.rgb;
	if (block.y >= -0.001) {
		DEPTH = pavement_depth(road_surface, CAMERA_POSITION_WORLD, INV_VIEW_MATRIX, PROJECTION_MATRIX,
				VERTEX, VIEW, FRAGCOORD.z);
		float x = abs(block.x);
		float y = min(block.y, road_length - block.y);
		float fade = 1.0 - smoothstep(0.2, 1.5, length(fwidth(block)));
		float median = 1.0 - smoothstep(0.06, 0.15, abs(x - 0.18));
		float verge = 1.0 - smoothstep(0.05, 0.15, abs(x - 3.5));
		float stripe = step(0.48, fract(x)) * step(8.7, y) * step(y, 11.4);
		float stop = step(11.9, y) * step(y, 12.35) * step(x, 3.6);
		vec3 asphalt = vec3(0.088, 0.089, 0.092) + 0.013 * sin(x * 4.0);
		asphalt = mix(asphalt, vec3(0.93,0.64,0.10), median * fade * step(12.4,y));
		asphalt = mix(asphalt, vec3(0.8), fade * max(max(stop,stripe),verge * step(12.4,y)));
		float joint = step(0.95, fract(y / 2.0));
		vec3 walk = vec3(0.38,0.36,0.32) * (1.0 - 0.43 * joint * fade);
		walk *= mix(0.61, 1.0, smoothstep(6.0,6.35,x));
		ALBEDO = mix(asphalt, walk, step(6.0, x) * step(8.5, y));
		float curb = step(5.96, x) * step(x, 6.32) * step(9.0, y);
		float ramp = step(6.32, x) * step(x, 7.3) * step(9.0, y) * step(y, 10.1);
		ALBEDO = mix(ALBEDO, vec3(0.67,0.07,0.028), curb * step(y, 16.0));
		ALBEDO = mix(ALBEDO, vec3(0.88,0.53,0.03), ramp);
		float wet = wetness * (1.0 - 0.7 * step(6.0, x) * step(8.5, y));
		ALBEDO *= 1.0 - 0.38 * wet;
		ROUGHNESS = mix(0.88, 0.13, wet);
		if (night > 0.0) {
			float light = texture(streets, street_uv(road_surface.xz)).r;
			// Let the paint and curbs catch more light than the asphalt up close.
			vec3 response = mix(0.36 + ALBEDO * 1.6, vec3(1.0), smoothstep(100.0, 550.0, length(VERTEX)));
			EMISSION = street_light(road_surface.xz, light) * response;
		}
		if (wet * night > 0.0 && road_length > 33.0) {
			// Project the mirrored pair of corner lamps onto the road plane.
			vec2 reflected = block - eye.xz * (7.72 / max(eye.y, 0.4));
			vec2 a = (reflected - vec2(4.97,12.0)) / vec2(1.05,3.8);
			vec2 b = (reflected - vec2(-4.97,road_length-12.0)) / vec2(1.05,3.8);
			float streak = 1.0 / (0.42 + min(dot(a,a), dot(b,b)));
			EMISSION += vec3(2.1,1.05,0.4) * wet * night * streak;
		}
	} else if (COLOR.a < 0.75 && COLOR.a > 0.25) {
		EMISSION = COLOR.rgb * night * 5.0;
	}
}
