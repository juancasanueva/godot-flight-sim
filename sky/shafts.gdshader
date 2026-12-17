shader_type fog;
uniform sampler2D field : repeat_enable, filter_linear;
uniform vec3 sun;
uniform float strength;
#include "res://sky/clouds.gdshaderinc"
#include "res://sky/beam.gdshaderinc"

// Project the moving gaps along the sunlight vector into the fog grid.
// The renderer integrates these lit cells up to each opaque surface.
void fog() {
	float height = 1.0 - smoothstep(1140.0,1550.0,WORLD_POSITION.y);
	float light = strength > 0.0 ? beam(WORLD_POSITION*0.001,sun,drift) : 0.0;
	// The fog grid drops densities below about 0.001. Distribute that first
	// step across cells rather than losing faint beams or filling the bay.
	float threshold = fract(52.982 * fract(dot(WORLD_POSITION, vec3(0.06711,0.00584,0.03573))));
	DENSITY = threshold < strength * height * light * 0.14 ? 0.00125 : 0.0;
	ALBEDO = vec3(0.97,0.92,0.87);
}
