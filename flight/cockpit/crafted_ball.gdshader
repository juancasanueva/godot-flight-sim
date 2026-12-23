shader_type spatial;
render_mode cull_disabled;
// The gyro horizon of ball.gdshaderinc in the light of crafted.gdshaderinc, behind its glass.
#include "res://flight/cockpit/steady.gdshaderinc"
#include "res://flight/cockpit/crafted.gdshaderinc"
#include "res://flight/cockpit/ball.gdshaderinc"
uniform float glow = 0.0; // Its own lamps,
uniform vec3 glow_tint : source_color = vec3(1.0); // and their colour.
uniform sampler2D wear : filter_linear_mipmap_anisotropic, repeat_enable;
// Where its light lies on the baked sheet: the middle, and the way to its right and upper edge.
uniform vec2 sheet_middle;
uniform vec2 sheet_right;
uniform vec2 sheet_up;
varying vec3 point;

void vertex() {
	HOLD_STEADY
	SEE_SKY
	point = VERTEX;
	UV2 = sheet_middle + sheet_right * (UV.x * 2.0 - 1.0) * 0.97 + sheet_up * (1.0 - UV.y * 2.0) * 0.97;
}

void fragment() {
	vec2 p = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y * 2.0);
	vec3 paint = ball(p) * 0.9;
	if (length(p) > 0.995) {
		discard; // After ball(), which compares each pixel with its neighbours.
	}
	vec3 at = pit_eye + pit_frame * (mat3(INV_VIEW_MATRIX) * VERTEX);
	mat3 to_view = mat3(VIEW_MATRIX) * transpose(pit_frame);
	vec3 n = normalize(transpose(to_view) * NORMAL);
	vec3 ambient;
	vec3 reflected;
	float open;
	baked_light(UV2, n, n, reflect(-(transpose(to_view) * VIEW), n), ambient, reflected, open);
	vec4 marks = texture(wear, point.xy / 0.21 + 0.13);
	ALBEDO = paint;
	EMISSION = paint * (ambient + glow_tint * glow) + ambient * (0.004 + 0.014 * smoothstep(0.35, 0.9, marks.r) + 0.012 * marks.g);
	METALLIC = 0.0;
	ROUGHNESS = clamp(0.16 + 0.5 * marks.r * marks.r, 0.1, 0.8);
	SPECULAR = 0.5;
	IRRADIANCE = vec4(0.0, 0.0, 0.0, 1.0);
	RADIANCE = vec4(reflected, 1.0);
	open_sun = sun_open(at, n, hash(FRAGCOORD.xy + fract(TIME * 7.13) * 61.0));
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 diffuse;
		vec3 shine;
		sun_on(NORMAL, LIGHT, VIEW, ROUGHNESS, vec3(0.04), LIGHT_COLOR * ATTENUATION * open_sun, diffuse, shine);
		DIFFUSE_LIGHT += diffuse;
		SPECULAR_LIGHT += shine;
	}
}
