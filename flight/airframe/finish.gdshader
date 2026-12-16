shader_type spatial;

uniform sampler2D livery : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D wear : filter_linear_mipmap_anisotropic;
varying vec3 local;

void vertex() {
	local = VERTEX;
}

void fragment() {
	vec3 base = texture(livery,UV).rgb;
	float rough = texture(wear,UV).g;
	// Streak the rinsed pigment aft, leaving the original markings intact.
	vec2 p = vec2(local.x + local.y * 0.79,local.z);
	float streak = 0.5 + 0.5*sin(p.x*91.0 + 1.8*sin(p.x*31.0) + p.y);
	streak *= 0.5 + 0.5*sin(19.0*p.x + 2.4*p.y);
	float soot = smoothstep(2.0,6.7,p.y) * streak;
	float scuff = smoothstep(0.39,0.68,rough);
	ALBEDO = base * (1.0 - 0.28*soot - 0.09*streak);
	METALLIC = mix(0.39,0.65,scuff);
	ROUGHNESS = clamp(rough*0.85 + 0.13*streak,0.21,0.74);
	CLEARCOAT = 0.45*(1.0-scuff);
	CLEARCOAT_ROUGHNESS = 0.27;
}
