shader_type spatial;
#include "res://scenery/relief/height.gdshaderinc"

// Lateral distance to centre line and metres to the closest junction.
varying vec2 block;

void vertex() {
	float span_z = length(MODEL_MATRIX[2].xyz);
	block = vec2(VERTEX.x, (0.5 - abs(VERTEX.z)) * span_z);
	vec2 p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
	VERTEX.y += max(0.0, elevation(p + gate_uv * span)) + 0.19;
	if (span_z > 5.0) {
		// Lower one overlap in the intersection, not the parked cars.
		VERTEX.y -= 0.04 * abs(MODEL_MATRIX[0].x);
	} else {
		block.y = -1.0;
	}
}

void fragment() {
	vec3 n = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	NORMAL = dot(n, VIEW) < 0.0 ? -n : n;
	ROUGHNESS = 0.52;
	ALBEDO = COLOR.rgb;
	if (block.y >= -0.001) {
		float x = abs(block.x);
		float y = block.y;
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
		ROUGHNESS = 0.88;
	}
}
