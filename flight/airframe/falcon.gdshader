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
uniform bool rigid_tail = false;
uniform bool fulcrum = false;
uniform bool flagon = false;
uniform bool diffuse_only = false;
uniform float pitch;
uniform float flex;

#include "res://sky/cover.gdshaderinc"
#include "res://flight/airframe/surfaces.gdshaderinc"
#include "res://flight/airframe/controls.gdshaderinc"
#include "res://flight/airframe/nozzle.gdshaderinc"
#include "res://flight/airframe/repaint.gdshaderinc"

varying vec3 shell;
varying float daylight;

void vertex() {
	shell = VERTEX;
	// Barak's controls already move as rigid children, including the rudder.
	if (!rigid_tail) {
		if (!twin) {
			deflect(VERTEX, NORMAL, TANGENT, BINORMAL);
		}
		controls(VERTEX, NORMAL, TANGENT, BINORMAL);
	}
	nozzle(VERTEX, NORMAL, TANGENT, BINORMAL);
	VERTEX.y += flex * max(0.0, abs(shell.x) - 1.54) * (1.0 - smoothstep(4.2, 5.2, shell.z));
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
	// The MiG's low wing sits below the other twins' paint mask.
	if (fulcrum) {
		local.y = shell.y;
	} else if (flagon) {
		local = (shell + vec3(0.0, 0.6, 0.0)) / vec3(1.0, 1.0, 1.58);
	}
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
