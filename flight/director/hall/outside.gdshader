shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
// The airfield beyond doors and windows, far enough away to look the same from everywhere.
uniform sampler2D airfield : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D ground : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 sky : source_color = vec3(1.0);
uniform vec3 land : source_color = vec3(1.0);
uniform float level = 1.0;
uniform float pale = 0.0; // Dusk takes the colours away.
uniform bool apron = false;

varying vec3 place;

const float BEARING = 0.28; // Its sun stands where the hangar's does.

void vertex() {
	place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	if (apron) {
		vec2 p = place.xz;
		vec2 cut = abs(fract(p / vec2(10.0, 7.5)) - 0.5);
		float joint = smoothstep(0.494, 0.499, max(cut.x, cut.y));
		vec3 slab = texture(ground, p / 6.0).rgb * (0.8 + 0.3 * texture(ground, p / 41.0).g);
		ALBEDO = slab * (1.0 - 0.6 * joint) * land * level * 0.95;
	} else {
		vec3 way = normalize(place - CAMERA_POSITION_WORLD);
		float high = asin(clamp(way.y, -1.0, 1.0)) * 180.0 / PI;
		vec2 at = vec2(0.5 + atan(way.x, -way.z) / TAU + BEARING, (40.0 - high) / 52.0);
		vec3 seen = textureLod(airfield, vec2(at.x, clamp(at.y, 0.004, 0.996)), 0.0).rgb;
		seen = mix(seen, vec3(dot(seen, vec3(0.2126, 0.7152, 0.0722))), pale);
		ALBEDO = seen * mix(land, sky, smoothstep(-0.5, 3.5, high)) * level;
	}
}
