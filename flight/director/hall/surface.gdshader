shader_type spatial;
// Walls, roof, steelwork and fittings: scanned relief laid on by the way each face looks, in baked light.
#include "light.gdshaderinc"

uniform vec3 tint : source_color = vec3(0.5);
uniform sampler2DArray colours : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray reliefs : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float layer = 0.0;
uniform float mean = 0.5; // Brightness of the layer, so that the tint is what one sees.
uniform float picture = 1.0; // How much of the scan's own light and dark shows.
uniform float tile = 2.0; // Metres.
uniform float depth = 1.0;
uniform float rough = 0.5;
uniform float metal = 0.0;
uniform float grime = 0.0;
uniform float stripes = 0.0; // Warning colours, metres per pair.
uniform bool turned = false; // Ribs run along the other side.
uniform sampler2D sheet : filter_linear_mipmap, repeat_disable; // Light of the large faces, on UV2,
uniform bool sheeted = false; // or in the colour of each corner.

varying vec3 place;
varying vec3 side;

void vertex() {
	place = VERTEX;
	side = NORMAL;
}

void fragment() {
	vec3 a = abs(side);
	vec3 across = vec3(1.0, 0.0, 0.0);
	vec3 up = vec3(0.0, 1.0, 0.0);
	if (a.y > max(a.x, a.z)) {
		up = vec3(0.0, 0.0, -1.0);
	} else if (a.x > a.z) {
		across = vec3(0.0, 0.0, 1.0);
	}
	if (turned) {
		vec3 swap = across;
		across = up;
		up = swap;
	}
	vec2 at = vec2(dot(place, across), -dot(place, up)) / tile;
	vec4 scan = texture(colours, vec3(at, layer));
	vec4 relief = texture(reliefs, vec3(at, layer));
	float broad = texture(reliefs, vec3(at * 0.137 + 0.31, 3.0)).b;
	float light_and_dark = dot(scan.rgb, BRIGHT) / mean;
	vec3 colour = tint * mix(1.0, light_and_dark, picture);
	if (stripes > 0.0) {
		float edge = fract((place.x + place.y + place.z) / stripes);
		float soft = max(fwidth((place.x + place.y + place.z) / stripes), 0.004);
		float black = smoothstep(0.0, soft, edge) * (1.0 - smoothstep(0.5, 0.5 + soft, edge));
		colour = mix(colour, vec3(0.02) * light_and_dark, black);
	}
	// Dust and hands, more of it low down; streaks where water ran.
	float worn = clouds(at * 1.7 + 3.0) * 0.6 + clouds(at * 7.0) * 0.4;
	float low = 1.0 - smoothstep(0.0, 1.6, place.y + 2.0);
	float streak = clouds(vec2(dot(place, across) * 11.0, place.y * 0.35)) * clouds(vec2(dot(place, across) * 1.3, 5.0)) * (1.0 - a.y);
	colour *= 1.0 - grime * (0.55 * low * worn + 0.5 * smoothstep(0.35, 0.9, streak) + 0.13 * worn);
	ALBEDO = colour;
	ROUGHNESS = clamp(rough * (0.72 + 0.56 * mix(relief.b, broad, 0.4)) + 0.15 * grime * worn, 0.05, 1.0);
	METALLIC = metal;
	vec2 lean = (relief.rg * 2.0 - 1.0) * depth;
	vec3 n = normalize(across * lean.x + up * lean.y + side * sqrt(max(1.0 - dot(lean, lean), 0.05)));
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	vec4 roots = sheeted ? texture(sheet, UV2) : COLOR;
	vec3 light = baked(roots) * leaning(place, side, n);
	IRRADIANCE = vec4(light, 1.0);
	vec3 way = reflect((INV_VIEW_MATRIX * vec4(-VIEW, 0.0)).xyz, n);
	vec3 seen = (shine * hall_seen(place, way, ROUGHNESS)).rgb;
	// Corners the light does not reach have nothing to mirror either.
	RADIANCE = vec4(seen * clamp(dot(light, BRIGHT) / max(dot(seen, BRIGHT), 0.0001) * 1.6, 0.0, 1.0), 1.0);
}
