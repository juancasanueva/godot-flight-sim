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
	// Leave traces of the target rings around the charred centre.
	float falloff = 1.0-smoothstep(3.,23.,length(local.xy-vec2(0.,26.)));
	float soot = .06*sin(local.x*8.0+sin(local.y*3.1)) + .07*cos(local.y*5.7);
	float scorch = smoothstep(.35,1.,damage) * clamp(.57+.43*falloff+soot,0.,1.);
	ALBEDO = mix(paint, vec3(.024,.019,.016), scorch);
	ROUGHNESS = .65;
	EMISSION = paint * (COLOR.a < .25 ? 4.0 : .16) * (1.-scorch);
}
