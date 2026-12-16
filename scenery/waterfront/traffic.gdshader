shader_type spatial;

#include "res://scenery/relief/height.gdshaderinc"
uniform float elapsed;
uniform float night;

void vertex() {
	// Instance -Z points down the lane. Sample the footprint, not just
	// the center, to pitch each car with the grade of the street.
	VERTEX.z -= mod(INSTANCE_CUSTOM.z + elapsed * INSTANCE_CUSTOM.y, INSTANCE_CUSTOM.x);
	if (MODEL_MATRIX[3].y == 0.0) {
		vec2 p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
		VERTEX.y += max(0.0, elevation(p + gate_uv * span)) + 0.28;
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
