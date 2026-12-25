shader_type spatial;
render_mode blend_mix, cull_disabled, shadows_disabled, unshaded;
// Window panes, a little dusty: the hall shows in them, and the outside behind.
#include "light.gdshaderinc"

uniform float dust = 0.07;

varying vec3 place;

void vertex() {
	place = VERTEX;
}

void fragment() {
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec3 look = (INV_VIEW_MATRIX * vec4(-VIEW, 0.0)).xyz;
	float facing = abs(dot(n, look));
	float mirror = 0.05 + 0.95 * pow(1.0 - facing, 5.0);
	vec3 seen = (shine * hall_seen(place, reflect(look, n), 0.08)).rgb;
	float dirt = dust * (0.5 + clouds(place.zy * 2.3) * 0.6 + clouds(place.zy * 19.0) * 0.4);
	vec3 lit = (shine * hall_seen(place, -look, 0.9)).rgb * 0.6;
	ALPHA = clamp(mirror + dirt, 0.0, 1.0);
	ALBEDO = (seen * mirror + lit * dirt) / max(ALPHA, 0.001);
}
