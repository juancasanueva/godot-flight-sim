shader_type spatial;
// A surface of a cockpit in the light of crafted.gdshaderinc, with relief and wear from scans.
#include "res://flight/cockpit/steady.gdshaderinc"
#include "res://flight/cockpit/crafted.gdshaderinc"
uniform vec4 tint : source_color;
uniform float roughness = 0.6;
uniform float metallic = 0.0;
uniform float glow = 0.0; // Letters lit from behind.
uniform vec3 glow_tint : source_color = vec3(1.0);
uniform sampler2D edge_map : filter_linear_mipmap_anisotropic, repeat_disable; // Rounded normal; alpha: edges.
uniform float rounded = 1.0; // Moving parts turn away from the baked normal.
uniform sampler2DArray relief : filter_linear_mipmap_anisotropic, repeat_enable; // Normal, gloss, tone.
uniform sampler2D wear : filter_linear_mipmap_anisotropic, repeat_enable; // Smudges, scratches, chips, blotches.
uniform float grain = 0.0; // Layer of the relief.
uniform float grain_size = 0.1; // Metres of one tile.
uniform float grain_depth = 1.0;
uniform float smudges = 1.0;
uniform float scratches = 1.0;
uniform float chips = 0.0; // How far edges are worn.
uniform vec3 under : source_color = vec3(0.45, 0.46, 0.44); // What shows there.
uniform float under_metal = 0.7;

varying vec3 point;
varying vec3 facing;

void vertex() {
	HOLD_STEADY
	SEE_SKY
	point = VERTEX;
	facing = NORMAL;
}

void fragment() {
	// Place in the cockpit, also for parts that move.
	vec3 at = pit_eye + pit_frame * (mat3(INV_VIEW_MATRIX) * VERTEX);
	mat3 to_view = mat3(VIEW_MATRIX) * transpose(pit_frame);
	vec3 plain = normalize(transpose(to_view) * NORMAL);
	vec3 n = plain;
	vec4 edge = texture(edge_map, UV2);
	vec3 soft = edge.rgb * 2.0 - 1.0;
	float corner_edge = 0.0;
	if (rounded > 0.5 && dot(soft, n) > 0.2) {
		n = normalize(soft);
		corner_edge = edge.a * smoothstep(0.03, 0.16, 1.0 - dot(n, plain));
	}

	// Relief laid on along the axis the surface faces most.
	vec3 side = abs(facing);
	vec2 sheet;
	vec3 u;
	vec3 v;
	if (side.z >= side.x && side.z >= side.y) {
		sheet = point.xy;
		u = vec3(1.0, 0.0, 0.0);
		v = vec3(0.0, 1.0, 0.0);
	} else if (side.y >= side.x) {
		sheet = point.xz;
		u = vec3(1.0, 0.0, 0.0);
		v = vec3(0.0, 0.0, 1.0);
	} else {
		sheet = point.zy;
		u = vec3(0.0, 0.0, 1.0);
		v = vec3(0.0, 1.0, 0.0);
	}
	vec4 fine = texture(relief, vec3(sheet.x / grain_size, -sheet.y / grain_size, grain));
	vec4 marks = texture(wear, vec2(sheet.x, -sheet.y) / 0.37);
	vec4 broad = texture(wear, vec2(sheet.y, sheet.x) / 1.13 + 0.37);
	vec3 bump = vec3(fine.xy * 2.0 - 1.0, 0.0) * grain_depth;
	mat3 pose = pit_frame * mat3(MODEL_MATRIX);
	n = normalize(n + pose * (u * bump.x + v * bump.y));

	vec3 ambient;
	vec3 reflected;
	float open;
	baked_light(UV2, plain, n, reflect(-(transpose(to_view) * VIEW), n), ambient, reflected, open);
	float corner = 1.0 - open;

	vec3 color = tint.rgb * (0.78 + 0.44 * fine.a) * (1.0 + 0.30 * (broad.a - 0.5) * smudges);
	color *= 1.0 - 0.42 * corner * (0.55 + 0.9 * broad.a);
	float rough = roughness + 0.30 * (fine.b - 0.5) + smudges * (0.30 * (marks.r - 0.32) + 0.12 * (broad.a - 0.5));
	rough -= scratches * 0.20 * marks.g;
	color = mix(color, vec3(0.42), 0.10 * scratches * marks.g);
	// Dust settles on what faces up.
	color = mix(color, vec3(0.30, 0.28, 0.25), smudges * 0.10 * smoothstep(0.35, 0.95, plain.y) * smoothstep(0.35, 0.8, broad.a + 0.4 * marks.r) * (1.0 - metallic));
	// Paint is gone from the edges hands and boots reach.
	float bare = chips * smoothstep(0.45, 0.72, corner_edge * (0.40 + 0.9 * broad.b + 0.8 * marks.b + 0.35 * (broad.a - 0.5)));
	color = mix(color, under, bare);
	rough = clamp(mix(rough, 0.42, bare) + corner * 0.12, 0.14, 1.0);
	float metal = mix(metallic, under_metal, bare);

	ALBEDO = color;
	METALLIC = metal;
	ROUGHNESS = rough;
	SPECULAR = 0.5;
	NORMAL = normalize(to_view * n);
	EMISSION = color * (1.0 - metal) * ambient + glow_tint * glow;
	IRRADIANCE = vec4(0.0, 0.0, 0.0, 1.0);
	RADIANCE = vec4(reflected, 1.0);
	open_sun = sun_open(at, plain, hash(FRAGCOORD.xy + fract(TIME * 7.13) * 61.0));
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 diffuse;
		vec3 shine;
		sun_on(NORMAL, LIGHT, VIEW, ROUGHNESS, mix(vec3(0.04), ALBEDO, METALLIC), LIGHT_COLOR * ATTENUATION * open_sun, diffuse, shine);
		DIFFUSE_LIGHT += diffuse;
		SPECULAR_LIGHT += shine;
	}
}
