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
uniform sampler2DArray far_pages : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform bool has_far_pages = false;
uniform vec2 page_origin;
uniform vec2 far_grid[560]; // 20 x 28 pages, two possible starting rows per cell
uniform vec3 page_camera;
uniform vec3 aircraft_focus = vec3(100000.0);
uniform float aircraft_scale = 1.0;

// Keep roughly a third of a mip more photo detail under minification.
// Scale both derivatives together to retain the anisotropic footprint.
const float PHOTO_GRAD = 0.8;

// Low passes reveal fine grain without sliding the pattern with the jet.
// Warp with the coarser relief to break up repeats, and mip before it aliases.
vec3 close_grain(sampler2D source, vec3 world, float relief_noise) {
	vec2 uv = (world.xz + world.y * vec2(0.57, -0.41) + relief_noise * vec2(3.0, 2.0)) / 24.0;
	vec2 dx = dFdx(uv);
	vec2 dy = dFdy(uv);
	float range_m = distance(world, aircraft_focus) / aircraft_scale;
	if (range_m < 640.0) {
		vec3 sample_grain = textureGrad(source, uv, dx, dy).rgb - 0.5;
		return sample_grain * (1.0 - smoothstep(200.0, 640.0, range_m));
	}
	return vec3(0.0);
}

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

vec3 far_photo(vec3 base, vec2 position) {
	vec2 grid = (position + page_origin) / 1932.183;
	vec2 dx = dFdx(grid) * PHOTO_GRAD;
	vec2 dy = dFdy(grid) * PHOTO_GRAD;
	int column = int(floor(grid.x));
	int half_row = int(floor(grid.y * 2.0));
	if (column < 0 || column >= 20 || half_row < 0 || half_row >= 56) {
		return base;
	}
	// Only the current half-row and the one above can overlap this point.
	for (int i = 0; i < 2; i++) {
		int row = half_row - i;
		if (row < 0) {
			break;
		}
		float layer = far_grid[(row / 2) * 20 + column][row % 2] - 1.0;
		if (layer >= 0.0) {
			vec2 uv = grid - vec2(float(column), float(row) * 0.5);
			vec2 offset = abs(uv - 0.5) * 1932.183;
			float edge = max(offset.x, offset.y);
			vec3 photo = textureGrad(far_pages, vec3(uv, layer), dx, dy).rgb;
			base = mix(photo, base, smoothstep(959.0, 966.09, edge));
		}
	}
	return base;
}

vec3 cached_photo(vec3 base, vec2 position) {
	vec3 mosaic = base;
	if (has_far_pages) {
		base = far_photo(base, position);
	}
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
