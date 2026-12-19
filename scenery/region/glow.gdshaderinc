// Fixed Bay grid, including the southern extension. Preserve distant streets
// through the mip chain without drawing extra geometry outside the near ring.
uniform sampler2D regional_streets : filter_linear_mipmap_anisotropic, repeat_disable;

float regional_light(vec2 p) {
	vec2 uv = (p + vec2(11354.435, 19644.94)) / vec2(38643.66, 54101.12);
	return texture(regional_streets, uv).r;
}
