shader_type spatial;

// Smoke-tinted canopy: the sky radiance and sun highlights follow the
// moving surface; a warm edge film appears at glancing angles.
void fragment() {
	float rim = pow(1.0-clamp(dot(NORMAL,VIEW),0.0,1.0),2.5);
	vec3 reflected = mat3(INV_VIEW_MATRIX) * reflect(-VIEW,NORMAL);
	float horizon = smoothstep(-0.15,0.18,reflected.y);
	ALBEDO = mix(vec3(0.035,0.048,0.065),vec3(0.095,0.16,0.26),horizon);
	ALBEDO = mix(ALBEDO, vec3(0.42,0.21,0.054),rim);
	METALLIC = 0.46;
	ROUGHNESS = 0.085;
	CLEARCOAT = 0.8;
	CLEARCOAT_ROUGHNESS = 0.1;
	ALPHA = 0.45 + 0.46*rim;
}
