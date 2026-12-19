shader_type spatial;

uniform float night;
instance uniform bool aircraft_normals = false;

void fragment() {
	// Preserve the curved Blender fuselages. Procedural traffic has no normal array.
	if (!aircraft_normals) {
		vec3 n = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
		NORMAL = dot(n, VIEW) < 0.0 ? -n : n;
	}
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.53;
	if (COLOR.a < 0.25) {
		// Headlights stay white even when instance paint darkens the body.
		EMISSION = (COLOR.b > 0.005 ? vec3(1.0, 0.84, 0.54) : vec3(1.0, 0.024, 0.003))
			* mix(0.45, 9.0, night);
		if (COLOR.r < 0.02 && COLOR.g > 0.92) {
			EMISSION = vec3(0.02, 1.0, 0.11) * mix(0.45, 9.0, night);
		}
	} else if (COLOR.a < 0.75) {
		EMISSION = vec3(1.0, 0.56, 0.21) * night;
		ROUGHNESS = 0.21;
	}
}
