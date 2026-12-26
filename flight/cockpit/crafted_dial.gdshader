shader_type spatial;
render_mode cull_disabled;
// A window of the panel in the light of crafted.gdshaderinc: a printed face that the daylight
// and its own lamps show, or a tube that glows, behind glass with dust and finger marks.
#include "res://flight/cockpit/steady.gdshaderinc"
#include "res://flight/cockpit/crafted.gdshaderinc"
#include "res://flight/cockpit/viper_ink.gdshaderinc"
uniform float gain = 1.0;
uniform float printed = 1.0; // 0 for a tube.
uniform float bulbs = 0.0; // 1 when its bright colours are lamps.
uniform float phosphor = 0.0; // 1 for a tube that only glows green,
uniform vec3 phosphor_tint = vec3(0.30, 1.0, 0.42); // and that green,
uniform vec3 phosphor_rest = vec3(0.004, 0.012, 0.016); // over the colour of its dark glass.
uniform float storm = 0.0; // Picture break-up after a hit, 0 to 1.
uniform bool lens = false; // Round instrument.
uniform float glow = 0.0; // Its own lamps,
uniform vec3 glow_tint : source_color = vec3(1.0); // and their colour.
uniform float smears = 1.0; // Finger marks that spread the sun over the glass.
uniform float mirrored_sun = 0.04; // Share of the sun that the glass throws back; a coat makes it less.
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
	if (lens && length(UV - 0.5) > 0.499) {
		discard;
	}
	vec2 uv = UV;
	vec2 dx = dFdx(UV);
	vec2 dy = dFdy(UV);
	float beat = floor(TIME * 24.0);
	if (storm > 0.0) {
		float row = floor(uv.y * 34.0);
		float slip = step(1.0 - 0.55 * storm, hash(vec2(row, beat)));
		uv.x = fract(uv.x + (hash(vec2(beat, row)) - 0.5) * 0.4 * storm * slip);
	}
	vec3 face = ink(uv, dx, dy).rgb;
	vec3 at = pit_eye + pit_frame * (mat3(INV_VIEW_MATRIX) * VERTEX);
	mat3 to_view = mat3(VIEW_MATRIX) * transpose(pit_frame);
	vec3 n = normalize(transpose(to_view) * NORMAL);
	vec3 ambient;
	vec3 reflected;
	float open;
	baked_light(UV2, n, n, reflect(-(transpose(to_view) * VIEW), n), ambient, reflected, open);

	vec3 tube = face * gain;
	tube = mix(tube, phosphor_tint * dot(tube, vec3(0.46, 0.62, 0.30)) + phosphor_rest, phosphor);
	if (storm > 0.0) {
		tube = mix(tube, vec3(0.5, 0.62, 0.58) * hash(floor(UV * 160.0) + beat), 0.45 * storm);
		tube *= 1.0 - 0.75 * storm * step(0.82, hash(vec2(beat, 3.0)));
	}
	float most = max(face.r, max(face.g, face.b));
	float lamp = bulbs * smoothstep(0.25, 0.6, most - min(face.r, min(face.g, face.b))) * smoothstep(0.2, 0.6, most);
	vec3 paper = face * 0.86;
	vec3 shown = mix(tube, mix(paper * (ambient + glow_tint * glow), face * 1.2, lamp), printed);

	// The glass: smudges scatter some light and dull its reflections.
	vec4 marks = texture(wear, point.xy / 0.21 + 0.13);
	float haze = 0.004 + 0.014 * smoothstep(0.35, 0.9, marks.r) + 0.012 * marks.g;
	ALBEDO = mix(vec3(0.012), paper * 0.8, printed * (1.0 - lamp));
	EMISSION = shown + ambient * haze;
	METALLIC = 0.0;
	ROUGHNESS = clamp(0.16 + 0.5 * smears * marks.r * marks.r, 0.1, 0.8);
	SPECULAR = 0.5;
	IRRADIANCE = vec4(0.0, 0.0, 0.0, 1.0);
	RADIANCE = vec4(reflected, 1.0);
	open_sun = sun_open(at, n, hash(FRAGCOORD.xy + fract(TIME * 7.13) * 61.0));
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 diffuse;
		vec3 shine;
		sun_on(NORMAL, LIGHT, VIEW, ROUGHNESS, vec3(mirrored_sun), LIGHT_COLOR * ATTENUATION * open_sun, diffuse, shine);
		DIFFUSE_LIGHT += diffuse;
		SPECULAR_LIGHT += shine;
	}
}
