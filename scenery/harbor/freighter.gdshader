shader_type spatial;

uniform float night;
varying vec3 local_pos;

void vertex() {
	local_pos = VERTEX;
}

// Reduce corrugations and plate seams to their average tone at flight altitude.
float stripes(float cycles, float footprint) {
	return cos(6.283185 * cycles) * (1.0 - smoothstep(0.18, 0.55, footprint));
}

float hash_cell(vec2 cell) {
	vec3 a = fract(cell.xyx * vec3(0.1031, 0.1030, 0.0973));
	a += dot(a, a.yzx + 33.33);
	return fract((a.x + a.y) * a.z);
}

void fragment() {
	vec3 p = local_pos;
	vec3 dx = dFdx(p), dy = dFdy(p);
	vec3 face = abs(normalize(cross(dx, dy)));
	vec3 width = abs(dx) + abs(dy);
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.63;
	// Vertex alpha is a material tag baked into the GLB by freighters.py.
	if (COLOR.a < 0.25) {
		EMISSION = COLOR.rgb * mix(COLOR.a < 0.1 ? 0.7 : 0.0, 9.0, night);
	} else if (COLOR.a < 0.7) {
		ROUGHNESS = 0.18;
		METALLIC = 0.37;
		EMISSION = night * vec3(1.0, 0.68, 0.32) * (0.66 + 0.32 * sin(floor(p.y) * 2.4));
	} else if (COLOR.a < 0.85) {
		// Irregular streaks below the bulwark and scuffing at the waterline.
		float lengthwise = p.z + 0.45 * p.x;
		float runoff = sin(lengthwise * 1.7 + sin(lengthwise * 0.8)) +
				sin(lengthwise * 4.7 + 0.035 * p.y) + sin(lengthwise * 0.63);
		float scale = hash_cell(floor(vec2(lengthwise * 5.0, p.y * 0.4)));
		float rust = smoothstep(1.1, 2.9, runoff) * smoothstep(2.0, 12.0, p.y);
		float salt = 1.0 - smoothstep(0.1, 1.8, abs(p.y - 0.55 + runoff * 0.14));
		float seam = pow(0.5 + 0.5 * stripes(p.y / 2.4, width.y / 2.4), 12.0);
		float plate = hash_cell(floor(vec2(lengthwise / 9.0, p.y / 2.4)));
		ALBEDO = mix(ALBEDO, vec3(0.32, 0.094, 0.039), (0.14 + 0.34 * scale) * rust);
		ALBEDO *= (0.92 + 0.16 * plate) * (1.0 - (0.18 * seam + 0.36 * salt) * (1.0 - face.y));
		ROUGHNESS -= 0.32 * salt;
	} else if (COLOR.a < 0.95) {
		float rib = stripes(p.z * 3.2, width.z * 3.2);
		float end_rib = stripes(p.x * 3.3, width.x * 3.3);
		float rim = abs(fract(p.x / 2.52) - 0.5);
		float edge = smoothstep(0.43, 0.49, rim) * (1.0 - face.x);
		ALBEDO *= (0.89 + 0.25 * mix(rib, end_rib, face.z)) * (1.0 - 0.42 * edge);
		ALBEDO *= 0.75 + 0.25 * smoothstep(12.8, 21.0, p.y);
		ROUGHNESS = 0.84;
	}
	// Six work lamps per side. Fake their pools on nearby surfaces rather
	// than scheduling two dozen additional lights for the water renderer.
	if (night > 0.0 && abs(p.z) < 72.0 && p.y > 8.0 && p.y < 15.65) {
		vec3 offset = vec3(abs(p.x) - 16.5, (p.y - 12.0) * 0.8, mod(p.z, 24.0) - 12.0);
		float spill = 1.0 - smoothstep(0.0, 42.0, dot(offset, offset));
		EMISSION += ALBEDO * vec3(1.0, 0.73, 0.42) * spill * night * smoothstep(8.0, 11.0, p.y);
	}
}
