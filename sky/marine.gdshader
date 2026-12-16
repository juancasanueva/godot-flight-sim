shader_type fog;
uniform sampler2D field : repeat_enable, filter_linear;
uniform float night = 0.0;
#include "res://sky/cover.gdshaderinc"

void fog() {
	// Pacific air flows east. Shape the bank in metres rather than stretching
	// the turbulence as the volume tapers at the headlands.
	vec3 p = WORLD_POSITION;
	vec3 q = (p - vec3(TIME * 11.0, 0.0, TIME * 1.6)) / vec3(535.0, 136.0, 390.0);
	float billow = 0.53*noise3(q) + 0.28*noise3(q*2.2) + 0.13*noise3(q*4.7) + 0.06*noise3(q*9.5);
	float ceiling = 87.0 + 344.0*(billow-0.5) - 0.018*p.x;
	float edge = max(abs(UVW.x-0.5), abs(UVW.z-0.5));
	float falloff = (1.0-smoothstep(0.26,0.49,edge)) * (1.0-smoothstep(0.84,1.0,UVW.y));
	float bank = 1.0-smoothstep(ceiling-60.0, ceiling+32.0, p.y);
	float wisp = smoothstep(0.28,0.67,billow);
	DENSITY = falloff * bank * (0.00017 + 0.00165*wisp);
	ALBEDO = vec3(0.85,0.9,0.98);
	EMISSION = mix(vec3(0.115,0.14,0.18),vec3(0.005,0.009,0.016),night);
}
