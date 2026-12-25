shader_type spatial;
// Clothes and skin of the ground crew. The ORM picture holds occlusion,
// roughness and, in blue, how much of the woven tile shows.
render_mode cull_back;

uniform sampler2D albedo : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D normal : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D orm : hint_default_white, filter_linear_mipmap_anisotropic;
uniform sampler2D cloth : hint_default_white, filter_linear_mipmap_anisotropic;
uniform float threads = 62.0;
// Light that passes through thin skin.
uniform vec3 flush = vec3(0.0);

void fragment() {
	vec3 surface = texture(orm, UV).rgb;
	vec3 tile = texture(cloth, UV * threads).rgb;
	vec2 slope = texture(normal, UV).rg * 2.0 - 1.0;
	slope += (tile.rg * 2.0 - 1.0) * surface.b * 0.8;
	NORMAL_MAP = vec3(slope * 0.5 + 0.5, 1.0);
	ALBEDO = texture(albedo, UV).rgb * mix(1.0, 0.72 + 0.5 * tile.b, surface.b);
	AO = surface.r;
	AO_LIGHT_AFFECT = 0.25;
	ROUGHNESS = surface.g;
	SPECULAR = mix(0.5, 0.25, surface.b);
	BACKLIGHT = flush;
}
