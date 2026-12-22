// Shared by the F-16 faces. They are far larger in the atlas than on screen, so average
// the texels under each pixel instead of skipping them.
uniform sampler2D atlas : source_color, filter_linear, repeat_disable;
uniform vec4 region = vec4(0.0, 0.0, 1.0, 1.0); // Position and size in the atlas.

vec4 ink(vec2 uv, vec2 dx, vec2 dy) {
	vec4 sum = vec4(0.0);
	for (int i = 0; i < 4; i++) {
		for (int j = 0; j < 4; j++) {
			vec2 at = uv + dx * (float(i) - 1.5) * 0.25 + dy * (float(j) - 1.5) * 0.25;
			vec4 texel = texture(atlas, region.xy + clamp(at, 0.002, 0.998) * region.zw);
			sum += vec4(texel.rgb * texel.a, texel.a);
		}
	}
	return sum / 16.0;
}
