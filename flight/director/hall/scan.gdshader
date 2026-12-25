shader_type spatial;
// Scanned equipment along the walls. All of it shares two piles of pictures; UV2 tells the layer.
#include "light.gdshaderinc"

uniform sampler2DArray colours : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray reliefs : filter_linear_mipmap_anisotropic, repeat_enable;

varying vec3 place;

void vertex() {
	place = VERTEX;
}

void fragment() {
	vec3 at = vec3(UV, round(UV2.x));
	vec4 colour = texture(colours, at);
	vec4 relief = texture(reliefs, at);
	ALBEDO = colour.rgb;
	METALLIC = clamp((1.0 - colour.a) / 0.98, 0.0, 1.0);
	ROUGHNESS = max(relief.b, 0.08);
	vec2 lean = relief.rg * 2.0 - 1.0;
	vec3 n = normalize(TANGENT * lean.x + BINORMAL * lean.y + NORMAL * sqrt(max(1.0 - dot(lean, lean), 0.05)));
	vec3 plain = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz;
	NORMAL = n;
	vec3 light = baked(COLOR);
	// The corners know the light, the relief how it falls.
	vec3 world = (INV_VIEW_MATRIX * vec4(n, 0.0)).xyz;
	light *= leaning(place, plain, world);
	IRRADIANCE = vec4(light, 1.0);
	vec3 way = reflect((INV_VIEW_MATRIX * vec4(-VIEW, 0.0)).xyz, world);
	vec3 seen = (shine * hall_seen(place, way, ROUGHNESS)).rgb;
	RADIANCE = vec4(seen * clamp(dot(light, BRIGHT) / max(dot(seen, BRIGHT), 0.0001) * 1.8, 0.0, 1.0), 1.0);
}
