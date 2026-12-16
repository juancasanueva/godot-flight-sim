shader_type spatial;

uniform sampler2D relief : filter_linear, repeat_disable;
uniform sampler2D bay : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D city : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D marin : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D presidio : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D downtown : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D micro : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec2 gate_uv;
uniform float span;
uniform sampler2D field : repeat_enable, filter_linear;
uniform vec3 sun = vec3(0.0);

#include "res://sky/cover.gdshaderinc"

varying float altitude;
varying float steepness;

float elevation(vec2 uv) {
	vec2 rg = textureLod(relief, uv, 0.0).rg;
	return dot(rg, vec2(256.0, 1.0)) * (255.0 / 16.0) - 16.0;
}

void vertex() {
	vec2 position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
	UV = position / span + gate_uv;
	altitude = elevation(UV);
	VERTEX.y = altitude;
	vec2 d = vec2(1.0 / 1280.0, 0.0);
	NORMAL = normalize(vec3(
		elevation(UV - d.xy) - elevation(UV + d.xy),
		2.0 * span / 1280.0,
		elevation(UV - d.yx) - elevation(UV + d.yx)));
	steepness = length(NORMAL.xz);
}

// Offsets and sizes in zoom-16 tiles from the bay raster's top-left corner.
// Keep derivative calculations outside the branch so anisotropic filtering also works at borders.
vec3 inset(vec3 base, sampler2D photo, vec2 tiles, vec2 origin, vec2 size) {
	vec2 uv = (tiles - origin) / size;
	vec2 dx = dFdx(uv);
	vec2 dy = dFdy(uv);
	vec2 edge = min(uv, 1.0 - uv) * size;
	float distance_to_edge = min(edge.x, edge.y);
	if (distance_to_edge > 0.0) {
		vec3 sample_color = textureGrad(photo, uv, dx, dy).rgb;
		return mix(base, sample_color, smoothstep(0.0, 0.19, distance_to_edge));
	}
	return base;
}

void fragment() {
	vec2 tiles = UV * 80.0;
	vec3 aerial = texture(bay, UV).rgb;
	aerial = inset(aerial, city, tiles, vec2(14.0, 32.0), vec2(32.0));
	aerial = inset(aerial, marin, tiles, vec2(12.0, 28.0), vec2(16.0, 12.0));
	aerial = inset(aerial, presidio, tiles, vec2(16.0, 42.0), vec2(16.0, 12.0));
	aerial = inset(aerial, downtown, tiles, vec2(32.0, 42.0), vec2(12.0));

	// Two scales of ridged noise: RG stores the surface gradient, B the relief.
	vec2 p = (UV - gate_uv) * span;
	vec3 strata = texture(micro, p / vec2(480.0, 330.0)).rgb - 0.5;
	vec3 grain = texture(micro, p.yx / 94.0).grb - 0.5;
	float grit = strata.b * 0.72 + grain.b * 0.52;
	float grass = smoothstep(0.008, 0.053, aerial.g - aerial.b);
	float rock = smoothstep(0.36, 0.69, steepness - 0.32 * strata.b);
	float shore = 1.0 - smoothstep(0.4, 3.8, altitude + 2.4 * grit);
	float dry = smoothstep(0.3, 1.7, altitude + grit);
	float detail = max(max(grass, rock), shore);

	// Preserve streets and rooftops. Break up green hills and expose stone
	// at high grades, with a damp band where the shore meets the ocean.
	vec3 land = aerial * mix(vec3(1.0), vec3(1.08, 1.04, 0.86), grass);
	land = mix(land, vec3(0.25, 0.205, 0.147) * mix(0.46, 1.0, dry), shore);
	vec3 stone = mix(vec3(0.085, 0.069, 0.064), vec3(0.27, 0.24, 0.215), 0.46 + strata.b);
	land = mix(land, stone, rock * 0.82);
	ALBEDO = land * 0.72 * (1.0 + grit * (0.10 + detail * 0.72 + rock * 0.58));
	if (sun.y > 0.0) {
		ALBEDO *= cloud_light(vec3(p.x, altitude, p.y), sun, TIME);
	}
	vec2 gradient = (strata.rg + grain.rg * 0.67) * (detail * 0.32 + rock * 0.68);
	NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX) * vec3(gradient.x, 0.0, gradient.y));
	ROUGHNESS = 0.94 - shore * (1.0 - dry) * 0.45;
}
