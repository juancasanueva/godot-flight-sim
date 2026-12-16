shader_type spatial;
render_mode unshaded, cull_disabled, world_vertex_coords;

uniform sampler2D field : repeat_enable, filter_linear_mipmap;
uniform float night;
varying vec2 world;
#include "res://scenery/harbor/swell.gdshaderinc"

void vertex() {
	world = VERTEX.xz;
	VERTEX.y = 0.23 + surface_height(world, CAMERA_POSITION_WORLD);
}

void fragment() {
	vec2 bubbles = texture(field, world / 1380.0 + vec2(sea_time * 0.001, 0.0)).rb;
	float turbulence = texture(field, world / 315.0).b;
	float aft = UV.y;
	float side = abs(UV.x - 0.5);
	float ridge = side - (0.014 + aft * 0.48) + (bubbles.x-0.5)*0.024;
	float bow = 1.0 - smoothstep(0.0, 0.019 + 0.065 * aft, abs(ridge));
	float crests = 0.5 + 0.5 * cos(295.0*ridge + 16.0*aft - 1.7*sea_time);
	float wash = smoothstep(0.33, 0.55, aft) *
			(1.0 - smoothstep(0.0, 0.067 + 0.14*aft, side));
	float foam = bow + wash * 1.48 + 0.44 * crests * (1.0 - smoothstep(0.01,0.11, abs(ridge)));
	foam *= smoothstep(0.0, 0.045, aft) * (1.0 - smoothstep(0.16, 1.0, aft));
	ALBEDO = mix(vec3(0.78,0.93,0.96), vec3(0.064,0.13,0.19), night);
	ALPHA = clamp(foam * (0.18 + bubbles.y * 0.52 + turbulence * 0.63), 0.0, 0.92);
}
