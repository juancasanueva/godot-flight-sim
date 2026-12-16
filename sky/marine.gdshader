shader_type fog;
uniform sampler2D field : repeat_enable, filter_linear;
uniform float night = 0.0;
uniform float drift;
uniform float inflow;
uniform vec3 sun;
#include "res://sky/cover.gdshaderinc"

void fog() {
	// Metres from the span. Funnel the Pacific layer between the headlands
	// and fan out toward Alcatraz, with a shallower branch along Crissy Field.
	vec3 p = WORLD_POSITION;
	float bay = smoothstep(-350.0,3900.0,p.x);
	float ocean = 1.0-smoothstep(-4600.0,-500.0,p.x);
	float axis = -760.0*bay + 160.0*sin(0.0012*p.x-drift*0.015);
	float width = 940.0 + 1450.0*ocean + 1160.0*bay;
	float edge = abs(p.z-axis)/width;
	float coast = abs(p.z-910.0-0.18*p.x)/680.0;
	edge = min(edge,coast+0.38 + 2.0*(1.0-bay));

	// Wind shear across the inversion stretches the crests downwind.
	vec3 q = (p-vec3(11.0*drift+0.63*p.y,0.0,1.6*drift))/vec3(540.0,146.0,395.0);
	float roll = noise3(q*0.41);
	float billow = 0.49*noise3(q) + 0.29*noise3(q*2.2) + 0.15*noise3(q*4.7) + 0.07*noise3(q*9.5);
	float front = 2950.0*inflow + 1230.0*sin(drift*0.022) + (roll-0.5)*3150.0;
	float bank = 1.0-smoothstep(front-730.0,front+1150.0,p.x);
	bank *= 1.0-smoothstep(0.58,1.19,edge + 0.53*(0.5-roll));
	float ceiling = 134.0*inflow + 73.0*ocean - 56.0*bay + 140.0*(roll-0.5) + 395.0*(billow-0.5);
	bank *= 1.0-smoothstep(ceiling-61.0,ceiling+27.0,p.y);
	bank *= 1.0-smoothstep(0.39,0.5,max(abs(UVW.x-0.5),abs(UVW.z-0.5)));
	float wisp = smoothstep(0.24,0.71,billow);
	DENSITY = bank * (0.00027 + 0.00215*wisp)*inflow;
	float crest = smoothstep(ceiling-72.0,ceiling+12.0,p.y);
	vec3 tint = mix(vec3(0.52,0.29,0.16),vec3(0.29,0.36,0.47),smoothstep(0.08,0.42,sun.y));
	ALBEDO = vec3(0.85,0.9,0.98);
	EMISSION = mix(tint*(0.33+0.75*crest),vec3(0.005,0.009,0.016),night);
}
