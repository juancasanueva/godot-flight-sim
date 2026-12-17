// Hinge locations in the original GLB coordinates, before sweep or fold.
uniform vec4 flap_span; // inner, outer, aileron split, skin height
uniform vec3 flap_line; // root station, sweep slope, trailing limit
uniform vec4 stabilator; // inner edge, leading limit, height, pivot station
uniform float tail_span = 20.0;
uniform vec3 fin_line; // station at y=1, slope, maximum height
uniform float aileron;
uniform float landing;
uniform float braking;
uniform bool toe_brake;
uniform bool tomcat;
uniform float fold;
uniform vec2 fold_pivot;

mat2 hinge_rotation(float a) {
	return mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a)));
}

void controls(inout vec3 p, inout vec3 n, inout vec3 t, inout vec3 b) {
	float span = abs(p.x);
	float side = sign(p.x);
	float bank = aileron * side;
	float angle = 0.0;
	vec2 pivot = vec2(0.0);
	if (span > stabilator.x && span < tail_span && p.z > stabilator.y && abs(p.y - stabilator.z) < 0.37) {
		// Differential stabilators supplement roll, particularly on the F-14.
		angle = (-0.55 * clamp(pitch, -0.6, 0.6) + bank * (tomcat ? 0.56 : 0.22))
			* smoothstep(stabilator.x, stabilator.x + 0.23, span);
		pivot = stabilator.zw;
	} else if (span > flap_span.x && span < flap_span.y && p.z < flap_line.z
			&& abs(p.y - flap_span.w) < 0.27) {
		float station = flap_line.x + flap_line.y * span;
		float outer = smoothstep(flap_span.z - 0.08, flap_span.z + 0.08, span);
		// The Su-15TM's aileron hinges sit aft of the inboard flap line.
		if (flagon) {
			station += 0.30 * outer;
		}
		float droop = landing * mix(0.54, 0.26, outer);
		angle = (droop + bank * outer) * smoothstep(0.0, 0.09, p.z - station);
		pivot = vec2(flap_span.w, station);
	}
	if (angle != 0.0) {
		mat2 turn = hinge_rotation(angle);
		p.yz = turn * (p.yz - pivot) + pivot;
		n.yz = turn * n.yz;
		t.yz = turn * t.yz;
		b.yz = turn * b.yz;
	}
	if (twin && p.y > 1.0 && p.y < fin_line.z && (flagon || span > 0.85)) {
		float hinge = fin_line.x + fin_line.y * (p.y - 1.0);
		float yaw = rudder * 0.65 + (toe_brake ? side * braking * 0.48 : 0.0);
		mat2 turn = hinge_rotation(-yaw * smoothstep(1.0, 1.42, p.y)
			* smoothstep(0.0, 0.1, p.z - hinge));
		p.xz = turn * vec2(0.0, p.z - hinge) + vec2(p.x, hinge);
		n.xz = turn * n.xz;
		t.xz = turn * t.xz;
		b.xz = turn * b.xz;
	}
	if (fold > 0.0 && span > fold_pivot.x) {
		// The Hornet's fixed slat ends at 4.62 m, farther out than the
		// rear hinge. Blend back to the main axis before the tip rail.
		float slat = (1.0 - smoothstep(2.0, 3.3, p.z)) * (1.0 - smoothstep(4.64, 6.3, span));
		vec2 hinge = mix(fold_pivot, vec2(4.63, 0.59), slat);
		if (span <= hinge.x) {
			return;
		}
		vec2 root = hinge * vec2(side, 1.0);
		mat2 turn = hinge_rotation(side * fold);
		p.xy = turn * (p.xy - root) + root;
		n.xy = turn * n.xy;
		t.xy = turn * t.xy;
		b.xy = turn * b.xy;
	}
}
