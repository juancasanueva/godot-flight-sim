shader_type spatial;

uniform float elapsed;
#include "res://scenery/relief/road_height.gdshaderinc"
uniform float night;
uniform float cabs = 0.0; // Share of the cars that are yellow taxis.
uniform sampler2D routes : filter_linear, repeat_disable;

void vertex() {
	// Each row runs from one deck endpoint to the other. The sign of
	// speed chooses the heading; the signed lane offset stays fixed.
	float speed = INSTANCE_CUSTOM.z;
	float phase = fract(INSTANCE_CUSTOM.y + elapsed * speed);
	float step_uv = 1.0 / float(textureSize(routes, 0).x);
	vec2 uv = vec2(mix(step_uv * 0.5, 1.0 - step_uv * 0.5, phase), INSTANCE_CUSTOM.x);
	vec4 route = textureLod(routes, uv, 0.0);
	vec3 center = route.xyz;
	// Only regional ground fleets bind the Bay relief. Deck and world
	// traffic use the heights supplied by their own route atlases.
	if (span > 0.0) {
		center.y = road_height(center.xz, MAIN_CAM_INV_VIEW_MATRIX[3].xyz) + route.w;
	}
	vec2 du = vec2(step_uv, 0.0);
	vec3 ahead = normalize(textureLod(routes, uv + du, 0.0).xyz - textureLod(routes, uv - du, 0.0).xyz);
	vec3 right = normalize(cross(ahead, vec3(0.0, 1.0, 0.0)));
	vec3 up = cross(right, ahead);
	vec3 position = center + right * INSTANCE_CUSTOM.w;
	float size_factor = smoothstep(0.0, abs(speed) * 0.55, min(phase, 1.0 - phase));
	VERTEX = position + mat3(right * sign(speed), up, -ahead * sign(speed)) * VERTEX * size_factor;
	float seed = fract(float(INSTANCE_ID) * 0.618);
	if (COLOR.r > 0.6 && COLOR.a > 0.9) {
		COLOR.rgb *= seed < 0.1 ? vec3(0.91, 0.04, 0.023) :
				mix(vec3(0.022, 0.08, 0.14), vec3(1.0), seed * seed);
		if (fract(float(INSTANCE_ID) * 0.2763 + 0.37) < cabs) {
			COLOR.rgb = vec3(0.93, 0.47, 0.02);
		}
	}
}

void fragment() {
	vec3 n = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	NORMAL = dot(n, VIEW) < 0.0 ? -n : n;
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.45;
	if (COLOR.a < 0.25) {
		EMISSION = COLOR.rgb * mix(0.45, 9.0, night);
	}
}
