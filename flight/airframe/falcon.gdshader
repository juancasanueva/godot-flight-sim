shader_type spatial;
// Local GLBs use double-sided paint, including the exhaust interiors.
render_mode cull_disabled;

uniform sampler2D livery : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D wear : filter_linear_mipmap_anisotropic;
uniform sampler2D rivets : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D field : repeat_enable, filter_linear;
uniform vec3 sun = vec3(0.0);
uniform int scheme = 0;
uniform bool twin = false;
uniform bool diffuse_only = false;
uniform float pitch;
uniform float flex;

#include "res://sky/cover.gdshaderinc"
#include "res://flight/airframe/surfaces.gdshaderinc"
#include "res://flight/airframe/nozzle.gdshaderinc"
#include "res://flight/airframe/repaint.gdshaderinc"

varying vec3 shell;
varying float daylight;

void vertex() {
	// This artist's wings and tail share vertices with the body. Blend
	// deformation into their roots instead of cutting the painted mesh.
	shell = VERTEX;
	if (!twin) {
		deflect(VERTEX, NORMAL, TANGENT, BINORMAL);
	}
	float span = abs(shell.x);
	if (twin) {
		VERTEX.y += flex * max(0.0, span - 1.54) * (1.0 - smoothstep(4.2, 5.2, shell.z));
	} else if (shell.z > 3.9 && span > 0.8) {
		float angle = 0.55 * clamp(pitch, -0.6, 0.6) * smoothstep(0.8, 1.15, span);
		mat2 turn = mat2(vec2(cos(angle), sin(angle)), vec2(-sin(angle), cos(angle)));
		vec2 pivot = vec2(-0.15, 5.55);
		VERTEX.yz = turn * (shell.yz - pivot) + pivot;
		NORMAL.yz = turn * NORMAL.yz;
		TANGENT.yz = turn * TANGENT.yz;
		BINORMAL.yz = turn * BINORMAL.yz;
	} else {
		VERTEX.y += flex * max(0.0, span - 1.54);
		VERTEX.y -= rudder * sign(shell.x) * max(0.0, shell.z - 2.64)
			* smoothstep(1.45, 1.7, span) * (1.0 - smoothstep(4.4, 4.52, span));
	}
	nozzle(VERTEX, NORMAL, TANGENT, BINORMAL);
	vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	daylight = 1.0;
	if (sun.y > 0.0 && world.y < 2900.0) {
		daylight = mix(cloud_light(world, sun, cloud_time), 1.0, smoothstep(1800.0, 2900.0, world.y));
	}
}

void fragment() {
	vec3 base = texture(livery, UV).rgb;
	vec2 orm = diffuse_only ? vec2(0.55, 0.12) : texture(wear, UV).gb;
	vec3 local = twin ? (shell - vec3(0.0, 0.55, 0.0)) / vec3(1.38, 1.0, 1.21) : shell;
	if (scheme > 0 && local.y > -0.28 && local.z < 6.1 && local.z > -5.8) {
		bool fin = local.y > 0.95 && local.z > 2.0;
		vec2 p = vec2(fin ? 8.0 + local.y : abs(local.x) + 0.35, local.z);
		base = repaint(base, p, fin);
	}
	ALBEDO = base * daylight;
	ROUGHNESS = orm.x;
	METALLIC = orm.y;
	NORMAL_MAP = diffuse_only ? vec3(0.5, 0.5, 1.0) : texture(rivets, UV).rgb;
}
