shader_type spatial;

#include "res://scenery/relief/road_height.gdshaderinc"
uniform float elapsed;
uniform float night;
uniform float density = 1.0;

float travel(vec4 lane) {
	if (lane.w < 0.0) {
		return mod(lane.z + elapsed * lane.y, lane.x);
	}
	// Each car clears the junction once per cycle, staggered within its
	// 16 s green window. Hold a car length behind the preceding vehicle.
	float order = floor(lane.z);
	float slot = 1.0 + 3.4*order + fract(lane.z);
	float t = mod(elapsed + lane.w - slot, 32.0);
	float stop = lane.x - 8.0 - 7.0*order;
	float speed = max(lane.y, stop/26.0);
	float left = max(0.0, stop - speed*t);
	float braking = left*left / max(0.01,left + 8.0*(1.0-left/stop));
	float go = smoothstep(30.0 - order*0.72, 32.0, t);
	return mix(stop-braking, lane.x, go);
}

void vertex() {
	// Instance -Z points down the lane. Sample the footprint, not just
	// the center, to pitch each car with the grade of the street.
	float seed = fract(float(INSTANCE_ID)*0.618 + MODEL_MATRIX[3].x*0.137);
	if (seed > density) {
		VERTEX = vec3(0.0);
	} else {
		VERTEX.z -= travel(INSTANCE_CUSTOM);
	}
	if (MODEL_MATRIX[3].y == 0.0) {
		vec2 p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
		VERTEX.y += road_height(p, MAIN_CAM_INV_VIEW_MATRIX[3].xyz) + 0.28;
	}
}

void fragment() {
	vec3 n = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	NORMAL = dot(n, VIEW) < 0.0 ? -n : n;
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.46;
	if (COLOR.a < 0.25) {
		EMISSION = (COLOR.b > 0.005 ? vec3(1.0, 0.84, 0.54) : vec3(1.0, 0.024, 0.003))
			* mix(0.45, 9.0, night);
	}
}
