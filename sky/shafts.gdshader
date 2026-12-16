shader_type fog;
uniform sampler2D field : repeat_enable, filter_linear;
uniform vec3 sun;
uniform float strength;
uniform float drift;
#include "res://sky/cover.gdshaderinc"

#include "res://sky/beam.gdshaderinc"

// Project the moving gaps along the sunlight vector into the fog grid.
// The renderer integrates these lit cells up to each opaque surface.
void fog() {
	float height = 1.0 - smoothstep(980.0,1550.0,WORLD_POSITION.y);
	DENSITY = strength * beam(WORLD_POSITION*0.001,sun,drift) * height * 0.000105;
	ALBEDO = vec3(0.97,0.92,0.87);
	EMISSION = mix(vec3(1.25,0.52,0.14),vec3(0.33,0.39,0.43),smoothstep(0.1,0.5,sun.y));
}
