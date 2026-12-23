shader_type spatial;
render_mode unshaded, cull_disabled;
#include "res://flight/cockpit/steady.gdshaderinc"
// One instrument face or display behind glass.
#include "res://flight/cockpit/viper_ink.gdshaderinc"
uniform float gain = 1.0;
uniform float sheen = 0.5; // How much sky the glass reflects.
uniform vec3 sun_local;
uniform float daylight = 1.0;
uniform float phosphor = 0.0; // 1 for a tube that only glows green.
uniform float storm = 0.0; // Picture break-up after a hit, 0 to 1.
uniform bool lens = false; // Round instrument.
varying vec3 facing;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);
}

void vertex() {
	HOLD_STEADY
	facing = pilot_eye.xyz - VERTEX;
}

void fragment() {
	vec2 uv = UV;
	vec2 dx = dFdx(UV);
	vec2 dy = dFdy(UV);
	float beat = floor(TIME * 24.0);
	if (storm > 0.0) {
		float row = floor(uv.y * 34.0);
		float slip = step(1.0 - 0.55 * storm, hash(vec2(row, beat)));
		uv.x = fract(uv.x + (hash(vec2(beat, row)) - 0.5) * 0.4 * storm * slip);
	}
	vec4 face = ink(uv, dx, dy);
	vec3 color = face.rgb * gain;
	color = mix(color, vec3(0.30, 1.0, 0.42) * dot(color, vec3(0.46, 0.62, 0.30)) + vec3(0.004, 0.012, 0.016), phosphor);
	if (storm > 0.0) {
		color = mix(color, vec3(0.5, 0.62, 0.58) * hash(floor(UV * 160.0) + beat), 0.45 * storm);
		color *= 1.0 - 0.75 * storm * step(0.82, hash(vec2(beat, 3.0)));
	}
	// The sky in the glass, and the sun when it stands behind the pilot.
	vec3 eye = normalize(facing);
	vec3 bounce = vec3(-eye.xy, eye.z);
	float edge = lens ? smoothstep(0.55, 1.0, length(UV - 0.5) * 2.0) : 0.0;
	float sky = smoothstep(0.1, 0.75, bounce.y + 0.5 * (UV.x - UV.y) + 0.35 * edge);
	float glare = pow(max(dot(bounce, normalize(sun_local + vec3(0.0, 0.0, 0.0001))), 0.0), 90.0);
	vec3 reflected = (vec3(0.20, 0.28, 0.36) * sky * 0.16 + vec3(1.0, 0.86, 0.66) * glare * 0.5) * sheen * daylight;
	ALBEDO = color + reflected;
	if (lens && length(UV - 0.5) > 0.499) {
		discard;
	}
}
