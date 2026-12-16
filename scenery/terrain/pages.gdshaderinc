// Fixed sampler budget; blend back to the resident photo at page edges.
uniform sampler2D page_0 : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D page_1 : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D page_2 : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D page_3 : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec2 center_0 = vec2(100000.0);
uniform vec2 center_1 = vec2(100000.0);
uniform vec2 center_2 = vec2(100000.0);
uniform vec2 center_3 = vec2(100000.0);

vec3 page_sample(vec3 base, sampler2D page, vec2 offset) {
	vec2 uv = offset / 1932.183 + 0.5;
	vec2 dx = dFdx(uv);
	vec2 dy = dFdy(uv);
	float edge = max(abs(offset.x), abs(offset.y));
	if (edge < 966.09) {
		return mix(textureGrad(page, uv, dx, dy).rgb, base, smoothstep(959.0, 966.09, edge));
	}
	return base;
}

vec3 cached_photo(vec3 base, vec2 position) {
	base = page_sample(base, page_0, position - center_0);
	base = page_sample(base, page_1, position - center_1);
	base = page_sample(base, page_2, position - center_2);
	return page_sample(base, page_3, position - center_3);
}
