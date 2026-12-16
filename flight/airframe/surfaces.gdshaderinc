uniform float rudder;

// The upright fin shares the shell mesh. Rotate its painted trailing
// edge and the separate trim strips together, keeping the cap fixed.
void deflect(inout vec3 point, inout vec3 n, inout vec3 t, inout vec3 b) {
	if (point.y > 1.1 && point.y < 3.29 && point.z > 4.5) {
		float hinge = 4.51 + 0.40 * (point.y - 1.15);
		vec2 offset = point.xz - vec2(0.0, hinge);
		// The top row spans 2.36 to 3.29; match its linear interpolation.
		float flap = smoothstep(1.1, 1.45, point.y) * min(1.0, (3.29 - point.y) / 0.93);
		float angle = rudder * flap * smoothstep(0.0, 0.08, offset.y);
		mat2 turn = mat2(vec2(cos(angle), -sin(angle)), vec2(sin(angle), cos(angle)));
		point.xz = turn * offset + vec2(0.0, hinge);
		n.xz = turn * n.xz;
		t.xz = turn * t.xz;
		b.xz = turn * b.xz;
	}
}
