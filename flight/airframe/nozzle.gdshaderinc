uniform vec3 nozzle_outlet;
uniform vec2 nozzle_sleeve;
uniform float nozzle_scale = 1.0;
uniform bool flat_nozzle = false;
uniform bool recessed_nozzle = false;

void nozzle(inout vec3 point, inout vec3 n, inout vec3 t, inout vec3 b) {
	float aft = point.z - nozzle_sleeve.x;
	// The YF-23 lip projects beyond the plume origin, above a fixed trough.
	if (recessed_nozzle && point.y < 0.45) {
		return;
	}
	float overhang = recessed_nozzle ? 0.10 : 0.05;
	if (aft <= 0.0 || point.z > nozzle_outlet.z + overhang || nozzle_scale == 1.0) {
		return;
	}
	vec2 center = nozzle_outlet.xy;
	if (point.x > 0.0) {
		center.x = -center.x;
	}
	vec2 offset = point.xy - center;
	if (flat_nozzle) {
		// The F-22's jaws move in pitch only. Leave the two sidewalls fixed.
		if (abs(offset.x) <= nozzle_sleeve.y + 0.002) {
			float slope = (nozzle_scale - 1.0) / (nozzle_outlet.z - nozzle_sleeve.x);
			float scale = 1.0 + slope * aft;
			float shear = offset.y * slope;
			point.y += offset.y * (scale - 1.0);
			n = normalize(vec3(n.x * scale, n.y, n.z * scale - n.y * shear));
			t = normalize(vec3(t.x, t.y * scale + t.z * shear, t.z));
			b = normalize(vec3(b.x, b.y * scale + b.z * shear, b.z));
		}
		return;
	}
	if (dot(offset, offset) > nozzle_sleeve.y * nozzle_sleeve.y) {
		return;
	}

	// Taper about each engine axis. Apply the same shear to tangent
	// directions and its inverse transpose to the painted normal.
	float slope = (nozzle_scale - 1.0) / (nozzle_outlet.z - nozzle_sleeve.x);
	float scale = 1.0 + slope * aft;
	point.xy += offset * (scale - 1.0);
	vec2 shear = offset * slope;
	n = normalize(vec3(n.xy, n.z * scale - dot(n.xy, shear)));
	t = normalize(vec3(t.xy * scale + t.z * shear, t.z));
	b = normalize(vec3(b.xy * scale + b.z * shear, b.z));
}
