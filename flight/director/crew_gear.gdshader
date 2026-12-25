shader_type spatial;
// Hard equipment of the ground crew without own textures: the vertex colour
// holds sRGB paint and roughness, the second UV metal and weave.

uniform sampler2D cloth : hint_default_white, filter_linear_mipmap_anisotropic;

void fragment() {
	vec3 tile = texture(cloth, UV * 34.0).rgb;
	// The same tile, much larger, breaks up the shine of plastic and metal.
	float worn = texture(cloth, UV * 1.7).b * 0.5 + texture(cloth, UV.yx * 4.3).b * 0.5;
	ALBEDO = pow(COLOR.rgb, vec3(2.2)) * mix(1.0, 0.7 + 0.5 * tile.b, UV2.y);
	METALLIC = UV2.x;
	ROUGHNESS = clamp(COLOR.a + (worn - 0.5) * 0.25 * (1.0 - UV2.y), 0.05, 1.0);
	NORMAL_MAP = vec3(mix(vec2(0.5), tile.rg, UV2.y * 0.8), 1.0);
	SPECULAR = mix(0.5, 0.25, UV2.y);
}
