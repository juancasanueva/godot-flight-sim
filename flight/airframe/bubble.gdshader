shader_type spatial;

// A light amber film when seen straight on, reflective gold at grazing angles.
void fragment() {
	float rim = pow(1.0-clamp(dot(NORMAL,VIEW),0.0,1.0),2.1);
	vec3 reflected = mat3(INV_VIEW_MATRIX) * reflect(-VIEW,NORMAL);
	float horizon = smoothstep(-0.15,0.18,reflected.y);
	ALBEDO = mix(vec3(0.16,0.072,0.019),vec3(0.34,0.215,0.094), horizon);
	ALBEDO = mix(ALBEDO, vec3(0.67,0.36,0.092), rim);
	METALLIC = 0.31;
	ROUGHNESS = 0.092;
	CLEARCOAT = 0.85;
	CLEARCOAT_ROUGHNESS = 0.08;
	ALPHA = 0.22 + 0.52*rim;
}
