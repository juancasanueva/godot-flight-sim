shader_type spatial;
render_mode cull_disabled;
// LED billboards. Every panel plays its own slow programme of abstract
// spots: gradients, bars, rings and sliding blocks, bright even by day.

#include "res://sky/horizon.gdshaderinc"
#include "res://scenery/nyc/city/panes.gdshaderinc"

uniform float night = 0.0;
uniform float clock = 0.0;
// Panels built at run time carry UV in panel units and a seed in UV2.
uniform bool planar = false;
uniform float channel = 0.0;

varying vec3 place;
varying vec3 world;
varying flat vec3 facing;
varying flat vec2 identity;

void vertex() {
	place = VERTEX;
	facing = NORMAL;
	identity = UV2;
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

vec3 swatch(float k) {
	const vec3 INKS[8] = { vec3(0.95, 0.06, 0.09), vec3(0.03, 0.22, 0.95), vec3(1.0, 0.62, 0.03), vec3(0.98, 0.98, 1.0),
			vec3(0.02, 0.62, 0.42), vec3(0.62, 0.05, 0.85), vec3(0.01, 0.72, 0.95), vec3(1.0, 0.20, 0.45) };
	return INKS[int(fract(k) * 7.99)];
}

vec3 spot(vec2 uv, float seed, float t, float aspect) {
	vec3 a = swatch(seed * 7.3);
	vec3 b = swatch(seed * 13.7 + 0.31);
	vec3 c = swatch(seed * 23.1 + 0.67);
	int kind = int(fract(seed * 41.0) * 5.99);
	vec2 q = (uv - 0.5) * vec2(aspect, 1.0);
	vec3 image = mix(a, b * 0.35, uv.y);
	if (kind == 0) {
		image = mix(image, c, step(length(q - vec2(0.3 * sin(t * 0.7), 0.0)), 0.30));
	} else if (kind == 1) {
		float bar = step(0.5, fract(uv.x * aspect * 3.0 - uv.y * 1.5 + t * 0.35));
		image = mix(a * 0.8, b, bar);
	} else if (kind == 2) {
		float r = fract(length(q) * 3.0 - t * 0.4);
		image = mix(b * 0.25, a, smoothstep(0.0, 0.1, r) * smoothstep(0.55, 0.45, r));
	} else if (kind == 3) {
		// Lines of unreadable type under a headline block.
		vec2 grid = vec2(uv.x * aspect * 9.0, uv.y * 7.0);
		float type = step(0.32, cell(floor(grid) + seed)) * step(abs(fract(grid.y) - 0.5), 0.28) * step(2.0, grid.y) * step(grid.y, 5.0);
		image = mix(a * 0.75, vec3(1.0), type * step(0.12, uv.x) * step(uv.x, 0.88));
	} else if (kind == 4) {
		// A horizon with a rising sun.
		float ridge = 0.35 + 0.08 * sin(uv.x * aspect * 5.0 + t * 0.2 + seed * 9.0);
		image = mix(mix(c, a, uv.y), b * 0.2, step(uv.y, ridge));
		image = mix(image, vec3(1.0, 0.86, 0.45), step(length(q - vec2(0.2, 0.06 + 0.03 * sin(t * 0.3))), 0.16) * step(ridge, uv.y));
	} else {
		vec2 tile = floor(vec2(uv.x * aspect, uv.y) * 4.0);
		image = mix(a, b, step(0.5, cell(tile + floor(t * 0.8 + cell(tile) * 3.0))));
	}
	return image;
}

void fragment() {
	vec2 uv = UV;
	float seed = identity.x;
	float aspect = max(identity.y, 0.2);
	vec2 metres = uv * 12.0;
	if (planar) {
		vec3 along = normalize(cross(vec3(0.0, 1.0, 0.0), normalize(facing)));
		metres = vec2(dot(place, along), place.y);
		uv = fract(metres / vec2(24.0, 16.0) + 0.5);
		aspect = 1.5;
		seed = fract(channel * 0.317 + 0.13);
	}
	float beat = clock / 9.0 + seed * 7.0;
	float show = floor(beat);
	float turn = smoothstep(0.93, 1.0, fract(beat));
	vec3 image = mix(spot(uv, cell(vec2(show, seed * 91.0)), clock, aspect), spot(uv, cell(vec2(show + 1.0, seed * 91.0)), clock, aspect), step(1.0 - uv.x, turn));
	// Diode rows resolve only from the street.
	float pixel = max(fwidth(metres.x), fwidth(metres.y));
	vec2 diode = abs(fract(metres / 0.16) - 0.5);
	image *= mix(0.82, 1.15 * step(max(diode.x, diode.y), 0.40), 1.0 - smoothstep(0.03, 0.12, pixel));
	ALBEDO = vec3(0.02);
	ROUGHNESS = 0.35;
	EMISSION = image * mix(0.62, 1.7, night);
	haze_land(length(world.xz - CAMERA_POSITION_WORLD.xz), ALBEDO, EMISSION, SPECULAR);
}
