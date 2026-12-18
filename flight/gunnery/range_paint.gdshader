shader_type spatial;

instance uniform float damage;
varying vec3 local;

void vertex() {
	local = VERTEX;
}

void fragment() {
	vec3 n = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	NORMAL = dot(n, VIEW) < 0.0 ? -n : n;
	vec3 paint = COLOR.rgb;
	if (COLOR.a > .71 && COLOR.a < .79) {
		vec2 p = local.xy - vec2(0.,26.);
		float r = length(p);
		float aa = max(.01, fwidth(r)*.55);
		float stripe = min(abs(r-9.0), abs(r-17.0));
		float ring = 1.0-smoothstep(2.-aa, 2.+aa, stripe);
		float center = 1.0-smoothstep(4.-aa, 4.+aa, r);
		paint = mix(vec3(.92,.9,.82), vec3(.96,.034,.003), max(center,ring));
		if (min(abs(p.x),abs(p.y)) < .29 && r > 11.) {
			paint = vec3(.016,.021,.027);
		}
	}
	float scorch = smoothstep(.5,1.,damage);
	ALBEDO = mix(paint, vec3(.024,.019,.016), scorch);
	ROUGHNESS = .65;
	EMISSION = paint * (COLOR.a < .25 ? 4.0 : .16) * (1.-scorch);
}
