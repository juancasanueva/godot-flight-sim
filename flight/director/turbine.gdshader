shader_type spatial;

uniform float ignition;
varying vec3 local;

void vertex() {
	local = VERTEX;
}

void fragment() {
	float r = length(local.xy);
	float angle = atan(local.y, local.x);
	vec3 steel = COLOR.rgb;
	// A single asymmetric spiral makes the shaft speed legible when the
	// blade tips are moving too quickly to follow individually.
	if (r < 0.23 && local.z > 0.16) {
		float stripe = smoothstep(0.91, 0.96, cos(angle - r * 25.0));
		steel = mix(steel, vec3(0.95, 0.84, 0.61), stripe * (1.0 - smoothstep(0.19, 0.23, r)));
	}
	if (r > 0.275 && r < 0.31 && local.z > 0.08) {
		// Recessed fasteners on the spinner's retaining collar.
		float bolt = length(vec2(r - 0.293, sin(angle * 7.0) * 0.042));
		steel *= 1.0 - smoothstep(0.006, 0.009, bolt) + smoothstep(0.011, 0.013, bolt);
	}
	float bevel = pow(max(0.0, dot(NORMAL, normalize(vec3(0.7, 0.4, 0.6)))), 4.0);
	float hot = 1.0 - smoothstep(-0.2, -0.07, local.z);
	float rim = smoothstep(0.7, 0.94, r) * (1.0 - smoothstep(0.94, 1.0, r));
	ALBEDO = steel;
	METALLIC = 0.68;
	ROUGHNESS = 0.38;
	EMISSION = steel * (0.25 + 0.9 * bevel) + vec3(1.0, 0.16, 0.018) * ignition * (2.1 * hot + 0.22 * rim);
}
