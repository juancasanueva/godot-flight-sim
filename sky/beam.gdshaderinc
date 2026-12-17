// Intersect the sun ray with two slices through the thick part of the
// moving deck. Resolve fine edges at the base only; the small extra cover
// approximates the unsampled cloud between slices.
float beam(vec3 p, vec3 sun_dir, float time) {
	vec3 slope = sun_dir / max(sun_dir.y, 0.045);
	vec3 base = p + slope * (1.69 - p.y);
	base.x += time * 0.013;
	float depth = cloud_density(base, false, true, cover_bias(base) + 0.115);
	if (depth > 2.0) { return 0.0; }
	vec3 top = base + slope * 0.43;
	depth += cloud_density(top, false, false, cover_bias(top) + 0.115);
	return exp(-depth * mix(3.2, 1.6, sun_dir.y));
}
