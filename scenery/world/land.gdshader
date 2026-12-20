shader_type spatial;
render_mode cull_disabled;

uniform sampler2D micro : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D base_photo : source_color, repeat_disable, filter_linear_mipmap_anisotropic;
uniform sampler2DArray detail : source_color, repeat_disable, filter_linear_mipmap_anisotropic;
uniform float tile_width = 1.0;
uniform bool has_base = false;
uniform int detail_mask = 0;
uniform sampler2D field : repeat_enable, filter_linear;
uniform vec3 sun = vec3(0.0);
#include "res://sky/cover.gdshaderinc"
#include "res://sky/horizon.gdshaderinc"

varying vec3 world;

void vertex() {
	// Both XYZ imagery and the DEM begin at the north-west corner.
	UV = VERTEX.xz / tile_width;
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	// Use the full tile's derivatives even across cell boundaries. Matching
	// the Bay's photo bias keeps anisotropic filtering sharp in low passes.
	vec2 dx = dFdx(UV) * 0.8;
	vec2 dy = dFdy(UV) * 0.8;
	vec2 grid = clamp(UV, vec2(0.0), vec2(1.0)) * 4.0;
	ivec2 cell = min(ivec2(grid), ivec2(3));
	int layer = cell.y * 4 + cell.x;
	bool inset = (detail_mask & (1 << layer)) != 0;

	vec2 p = world.xz;
	vec3 grain = texture(micro, p / 83.0).rgb - 0.5;
	if (inset || has_base) {
		vec3 photo;
		if (inset) {
			vec3 uv = vec3(grid - vec2(cell), float(layer));
			photo = textureGrad(detail, uv, dx * 4.0, dy * 4.0).rgb;
		} else {
			photo = textureGrad(base_photo, UV, dx, dy).rgb;
		}
		float grass = smoothstep(0.008, 0.053, photo.g - photo.b);
		vec3 land = photo * mix(vec3(1.0), vec3(1.08, 1.04, 0.86), grass);
		ALBEDO = land * 0.72 * (1.0 + grain.b * (0.10 + 0.42 * grass));
	} else {
		// Keep the fallback pattern anchored across tile boundaries.
		vec2 q = mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8)) * p;
		float cover = texture(micro, p / 2400.0).b * 0.6 + texture(micro, q / 580.0).g * 0.4;
		vec3 tint = mix(vec3(0.55,0.68,0.54), vec3(1.35,1.22,1.08), cover);
		tint = mix(tint, vec3(1.0), smoothstep(2300.0, 3300.0, world.y));
		ALBEDO = COLOR.rgb * tint * (0.83 + grain.b * 0.32);
	}
	if (sun.y > 0.0) {
		ALBEDO *= cloud_light(world, sun, cloud_time);
	}
	NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX) * vec3(grain.x, 0.0, grain.y) * 0.2);
	ROUGHNESS = 0.94;
	haze_land(distance(p, CAMERA_POSITION_WORLD.xz), ALBEDO, EMISSION, SPECULAR);
}
