// Fixed sampler budget; blend back to the resident photo at page edges.
uniform sampler2D page_0 : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D page_1 : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D page_2 : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D page_3 : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D page_4 : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D page_5 : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D page_6 : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D page_7 : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec2 center_0 = vec2(100000.0);
uniform vec2 center_1 = vec2(100000.0);
uniform vec2 center_2 = vec2(100000.0);
uniform vec2 center_3 = vec2(100000.0);
uniform vec2 center_4 = vec2(100000.0);
uniform vec2 center_5 = vec2(100000.0);
uniform vec2 center_6 = vec2(100000.0);
uniform vec2 center_7 = vec2(100000.0);
uniform float page_reach = 3500.0;
uniform bool extra_pages = false;
uniform vec3 page_camera;

// Keep roughly a third of a mip more photo detail under minification.
// Scale both derivatives together to retain the anisotropic footprint.
const float PHOTO_GRAD = 0.8;

vec3 page_sample(vec3 base, sampler2D page, vec2 offset) {
	vec2 uv = offset / 1932.183 + 0.5;
	vec2 dx = dFdx(uv) * PHOTO_GRAD;
	vec2 dy = dFdy(uv) * PHOTO_GRAD;
	float edge = max(abs(offset.x), abs(offset.y));
	if (edge < 966.09) {
		return mix(textureGrad(page, uv, dx, dy).rgb, base, smoothstep(959.0, 966.09, edge));
	}
	return base;
}

vec3 cached_photo(vec3 base, vec2 position) {
	vec3 mosaic = base;
	base = page_sample(base, page_0, position - center_0);
	base = page_sample(base, page_1, position - center_1);
	base = page_sample(base, page_2, position - center_2);
	base = page_sample(base, page_3, position - center_3);
	if (extra_pages) {
		base = page_sample(base, page_4, position - center_4);
		base = page_sample(base, page_5, position - center_5);
		base = page_sample(base, page_6, position - center_6);
		base = page_sample(base, page_7, position - center_7);
	}
	float range_m = length(vec3(position - page_camera.xz, page_camera.y));
	return mix(base, mosaic, smoothstep(0.63 * page_reach, 0.95 * page_reach, range_m));
}
