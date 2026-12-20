shader_type canvas_item;
render_mode unshaded;

uniform sampler2D coast : filter_linear, repeat_enable;
uniform vec2 dimensions;
uniform vec2 focus; // longitude, latitude in radians
uniform float radius;

float hash(vec2 p) {
	vec3 v = fract(p.xyx * vec3(0.1031, 0.1030, 0.0973));
	v += dot(v, v.yzx + 33.33);
	return fract((v.x + v.y) * v.z);
}

float noise_at(vec2 p) {
	vec2 cell = floor(p);
	vec2 f = smoothstep(vec2(0.0), vec2(1.0), fract(p));
	return mix(mix(hash(cell), hash(cell + vec2(1,0)), f.x),
		mix(hash(cell + vec2(0,1)), hash(cell + vec2(1,1)), f.x), f.y);
}

vec3 surface(vec3 n) {
	// Undo the view rotation to sample the equirectangular coastline.
	float c = cos(focus.y), s = sin(focus.y);
	vec2 angle = vec2(focus.x + atan(n.x, n.z*c - n.y*s), asin(clamp(n.y*c + n.z*s, -1.0, 1.0)));
	vec2 uv = vec2(0.5) + angle / vec2(TAU, -PI);
	uv.y = clamp(uv.y, 0.001, 0.999);
	vec2 p = uv * vec2(3072., 1536.);
	float relief = noise_at(p*.026)*.43 + noise_at(p*.07)*.27 + noise_at(p*.19)*.18 + noise_at(p*.44)*.12;
	vec2 shore = uv + (vec2(relief, noise_at(p*.21)) - .5) * vec2(.003,.004);
	float land = texture(coast, shore).a;
	vec2 dx = vec2(.00065, 0.), dy = vec2(0., .0013);
	float near_land = (texture(coast,shore+dx).a + texture(coast,shore-dx).a
		+ texture(coast,shore+dy).a + texture(coast,shore-dy).a)*.25;
	float light = smoothstep(-.43, .95, dot(n, normalize(vec3(-.69,.67,.39))));
	vec3 ocean = mix(vec3(.016,.054,.107), vec3(.047,.214,.324), light);
	vec3 soil = mix(vec3(.072,.19,.246), vec3(.24,.56,.63), light);
	vec3 color = mix(ocean, soil, land) * (.64 + .72*relief);
	color += abs(near_land - land)*vec3(.39,.72,.76);
	// A fine stipple and a 15 degree graticule follow the globe rather than the screen.
	vec2 cell = angle * (12. / PI);
	vec2 lines = abs(fract(cell+.5)-.5) / max(fwidth(cell), vec2(.0001));
	float grid = 1. - smoothstep(.08, .95, min(lines.x,lines.y));
	float dots = 1. - smoothstep(.05,.29,length(fract(cell*17.)-.5));
	dots *= 1. - smoothstep(.30,.58,max(fwidth(cell.x),fwidth(cell.y))*17.);
	color += vec3(.44,.8,.93) * (grid*.17 + land*dots*.32) * smoothstep(.05,.46,n.z);
	return color;
}

void fragment() {
	vec2 pos = (UV - .5) * dimensions / radius;
	float r = length(pos);
	float day = clamp(.64 - pos.x*.35 - pos.y*.41,.16,1.);
	if (r < 1.) {
		vec3 n = vec3(pos.x, -pos.y, sqrt(1.-r*r));
		vec3 color = surface(n);
		color += vec3(.25,.68,.94)*day*(.52*pow(1.-n.z,3.)+.66*exp(-abs(1.-r)*190.));
		COLOR = vec4(color,1.);
	} else {
		float d = (r-1.)*radius;
		float glow = .56*exp(-d*.135) + .27*exp(-d*.027);
		COLOR = vec4(.19,.62,.94,glow*day);
	}
}
