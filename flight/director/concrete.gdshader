shader_type spatial;

// Polished concrete, expansion joints and flush paint in hangar coordinates.
varying vec2 point;
uniform vec2 nose_contact;
uniform vec2 main_contact;

float grain(vec2 p) {
	vec3 q = fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
	q += dot(q,q.yzx+33.33);
	return fract((q.x+q.y)*q.z);
}

float noise_at(vec2 p) {
	vec2 f = smoothstep(vec2(0.),vec2(1.),fract(p));
	vec2 k = floor(p);
	return mix(mix(grain(k),grain(k+vec2(1,0)),f.x),
	           mix(grain(k+vec2(0,1)),grain(k+1.),f.x),f.y);
}

void vertex() {
	point = (MODEL_MATRIX * vec4(VERTEX,1.)).xz;
}

void fragment() {
	vec2 p = point;
	float mottling = noise_at(p*.7)*.55 + noise_at(p*5.)*.32 + noise_at(p*42.)*.13;
	vec2 joint = abs(mod(p,4.)-2.);
	float crack = 1.-smoothstep(.004,.023,min(joint.x,joint.y));
	float r = length(p);
	float edge = max(.005, fwidth(r));
	float rim = 1.-smoothstep(.025,.025+edge,abs(r-8.3));
	float dash = step(.38,fract(atan(p.y,p.x)*24./3.141593));
	rim += dash * (1.-smoothstep(.074,.074+edge,abs(r-8.58)));
	float lane = step(8.7,r)*step(abs(abs(p.x)-.115),.044);
	float paint = max(lane,rim) * smoothstep(.08,.38,mottling);
	ALBEDO = mix(vec3(.055,.078,.099)*(.56+.78*mottling),vec3(.88,.47,.09),paint)*(1.-.6*crack);
	vec2 mirrored = vec2(abs(p.x), p.y);
	float wheel = min(distance(mirrored, nose_contact), distance(mirrored, main_contact));
	ALBEDO *= (1.-.91*exp(-5.*wheel))*(.5+.5*smoothstep(.0,4.7,length(p*vec2(1.,.58))));
	ROUGHNESS = .085 + .21*mottling + .17*paint;
	METALLIC = .29;
}
