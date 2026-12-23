shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled;
// Clear glass over an instrument: only what it reflects, and the marks fingers leave on it.
#include "res://flight/cockpit/steady.gdshaderinc"
#include "res://flight/cockpit/crafted.gdshaderinc"
uniform sampler2D wear : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float open_sky = 0.55; // Share of the sky that shows in it.
varying vec3 point;

void vertex() {
	HOLD_STEADY
	SEE_SKY
	point = VERTEX;
}

void fragment() {
	vec3 at = pit_eye + pit_frame * (mat3(INV_VIEW_MATRIX) * VERTEX);
	mat3 to_view = mat3(VIEW_MATRIX) * transpose(pit_frame);
	vec3 n = normalize(transpose(to_view) * NORMAL);
	vec3 to_eye = transpose(to_view) * VIEW;
	vec4 marks = texture(wear, point.xy / 0.17);
	n = normalize(n + vec3(marks.a - 0.5, marks.r - 0.32, 0.0) * 0.05);
	vec3 mirrored = reflect(-to_eye, n);
	vec3 more = max(mirrored, vec3(0.0)) * mirrored;
	vec3 less = min(mirrored, vec3(0.0)) * mirrored;
	vec3 sky = sky_a * vec3(more.y, less.x, more.x) + sky_b * vec3(less.z, more.z, 0.0);
	float fresnel = 0.04 + 0.96 * pow(1.0 - max(dot(n, to_eye), 0.0), 5.0);
	float haze = 0.002 + 0.013 * smoothstep(0.35, 0.95, marks.r) + 0.012 * marks.g;
	vec3 seen = sky * USED * open_sky * (fresnel + haze) + pit_lamps * haze;
	float open = sun_open(at, n, hash(FRAGCOORD.xy + fract(TIME * 7.13) * 61.0));
	if (open > 0.0) {
		vec3 diffuse;
		vec3 shine;
		sun_on(n, pit_sun, to_eye, 0.16 + 0.4 * marks.r * marks.r, vec3(0.04), pit_sun_light * open, diffuse, shine);
		seen += min(shine, vec3(4.0)) + diffuse * haze * 2.0;
	}
	ALBEDO = seen;
}
