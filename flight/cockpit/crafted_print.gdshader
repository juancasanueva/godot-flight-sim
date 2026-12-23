shader_type spatial;
render_mode depth_draw_never, shadows_disabled;
// Words printed on a cockpit in the light of crafted.gdshaderinc, from a sheet of
// models/interior/lettering.py.
#include "res://flight/cockpit/steady.gdshaderinc"
#include "res://flight/cockpit/crafted.gdshaderinc"
uniform vec4 tint : source_color;
uniform sampler2D words : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D wear : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float glow = 0.0; // Letters lit from behind.
uniform vec3 glow_tint : source_color = vec3(1.0);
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
	vec3 ambient;
	vec3 reflected;
	float open;
	baked_light(UV2, n, n, n, ambient, reflected, open);
	float ink = texture(words, UV, -0.6).a;
	float worn = texture(wear, vec2(point.x + point.z, -point.y) / 0.21).g;
	ALBEDO = tint.rgb;
	ALPHA = clamp(ink * 1.15, 0.0, 1.0) * (1.0 - 0.5 * worn);
	ROUGHNESS = 0.7;
	METALLIC = 0.0;
	SPECULAR = 0.3;
	IRRADIANCE = vec4(0.0, 0.0, 0.0, 1.0);
	RADIANCE = vec4(0.0, 0.0, 0.0, 1.0);
	EMISSION = tint.rgb * ambient + glow_tint * glow;
	open_sun = sun_open(at, n, hash(FRAGCOORD.xy + fract(TIME * 7.13) * 61.0));
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 diffuse;
		vec3 shine;
		sun_on(NORMAL, LIGHT, VIEW, ROUGHNESS, vec3(0.04), LIGHT_COLOR * ATTENUATION * open_sun, diffuse, shine);
		DIFFUSE_LIGHT += diffuse;
	}
}
