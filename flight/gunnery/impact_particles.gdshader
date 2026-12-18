shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, skip_vertex_transform;

uniform sampler2D field : repeat_enable, filter_linear_mipmap;
uniform float night;
#include "res://scenery/harbor/swell.gdshaderinc"

const int WATER = 0;
const int GROUND = 1;
const int CONCRETE = 2;
const int METAL = 3;
const int BLAST = 4;
varying flat int surface;
varying flat float age;
varying flat float id;
varying flat vec3 seed;
varying flat float fade;
varying vec2 q;

void vertex() {
	age = INSTANCE_CUSTOM.r;
	surface = int(INSTANCE_CUSTOM.g);
	id = VERTEX.z;
	q = VERTEX.xy;
	bool water = surface == WATER;
	bool metal = surface == METAL;
	bool blast = surface == BLAST;
	vec3 normal = MODEL_MATRIX[1].xyz;
	vec3 base = MODEL_MATRIX[3].xyz;
	if (water) {
		base.y = surface_height(base.xz, CAMERA_POSITION_WORLD);
	}
	seed = fract(vec3(.7548777, .5698403, .438289) * (id + INSTANCE_CUSTOM.a * 71.0));
	float angle = id * 2.399963 + seed.z * .57 + INSTANCE_CUSTOM.a * 6.28;
	vec3 radial = MODEL_MATRIX[0].xyz * cos(angle) + MODEL_MATRIX[2].xyz * sin(angle);
	vec3 offset = vec3(0);
	vec3 axis = vec3(0);
	vec2 extent = vec2(0);
	fade = 1.0;
	if (id == 0.0) {
		// Anchor rings to the same moving swell as the bay's ship wakes.
		if (water) {
			float radius = .6 + 6.8 * (1.0-exp(-age*1.1));
			base.xz += q * radius;
			base.y = .16 + surface_height(base.xz, CAMERA_POSITION_WORLD);
			fade = 1.0-smoothstep(.35,2.8,age);
		} else if (surface == GROUND || surface == CONCRETE) {
			float radius = surface == GROUND ? .55 : .31;
			offset = mat3(MODEL_MATRIX) * vec3(q.x*radius,.022,q.y*radius);
			fade = 1.0-smoothstep(4.5,6.0,age);
		}
	} else if (id <= 10.0) {
		// A tight crown of water jets or a short conical fan of ejecta.
		float t = max(0.0,age-seed.y*.045);
		float lift = water ? 10.0+seed.x*18.0 : 3.0+seed.x*9.0;
		float spread = water ? .3+seed.z*3.4 : 1.0+seed.z*9.0;
		axis = normal * lift + radial * spread;
		axis *= t * (blast ? 3.4 : 1.0) / (1.0 + 1.8*t);
		axis.y -= 4.9*t*t;
		offset = axis*.53;
		extent = vec2((.15+seed.y*.35+t*.8)*(blast ? 3.3 : 1.0), length(axis)*.6);
		fade = 1.0-smoothstep(.16,water ? 1.18 : .58,age);
		if (metal) { fade = 0.0; }
	} else if (id <= 20.0) {
		// A slower bank of mist or dust hangs after the fast jets recede.
		float t = max(0.0,age-seed.z*.11);
		float grow = 1.0-exp(-t*5.0);
		float scale = blast ? 4.2 : (metal ? .52 : (water ? .73 : 1.0));
		offset = radial*(.2+seed.x*1.9)*grow;
		offset += normal*(.19+grow*seed.y*(water ? 3.8 : 1.38));
		offset *= scale;
		offset += vec3(.83,(blast ? 3.2 : .6)*seed.x,-.42)*t;
		extent = vec2((.27+grow*(.56+.69*seed.x)+t*.65)*scale);
		fade = smoothstep(.0,.06,t)*(1.0-smoothstep(.33,blast ? 3.8 : 1.8,t));
	} else if (id <= 51.0) {
		// Ballistic spray, spinning spall, and hot sparks. A single longer
		// streak leaves the metal in the incoming round's reflection plane.
		vec3 velocity = normal*(2.5+seed.x*12.0) + radial*(1.4+seed.y*7.0);
		velocity *= blast ? 3.6 : (metal ? 2.5 : 1.0);
		bool ricochet = metal && id == 21.0;
		if (ricochet) {
			float incidence = INSTANCE_CUSTOM.b;
			velocity = (normal*incidence + MODEL_MATRIX[0].xyz*sqrt(max(0.0,1.0-incidence*incidence)))*245.0;
		}
		float t = age/(1.0+age*(ricochet ? .4 : 1.65));
		offset = velocity*t;
		offset.y -= 4.9*age*age;
		axis = velocity;
		axis.y -= 9.8*age;
		float width = (.025+.052*seed.z)*(blast ? 1.85 : 1.0);
		float streak = metal || water || (blast && seed.z > .4) ? .02*length(axis) : width*1.65;
		extent = vec2(width,streak);
		fade = 1.0-smoothstep(.07,metal ? .48 : (blast ? 2.0 : 1.23),age);
	} else if (!water) {
		extent = vec2((blast ? 14.0 : 1.85)*(1.0+age*2.7));
		fade = 1.0-smoothstep(0.0,blast ? .22 : .105,age);
	}
	vec3 center = (VIEW_MATRIX * vec4(base+offset,1)).xyz;
	if (id > 0.0) {
		vec2 up = dot(axis,axis) < .00001 ? vec2(0,1) : normalize((mat3(VIEW_MATRIX)*axis).xy + vec2(.0001));
		center.xy += mat2(vec2(up.y,-up.x),up) * (q*extent);
	}
	VERTEX = fade > 0.0 ? center : vec3(0,0,1);
}

float turbulence(vec2 p) {
	vec2 uv = p*.013 + seed.xy;
	return dot(vec4(texture(field,uv).r, texture(field,uv*2.13).g,
		texture(field,uv*4.5).r, texture(field,uv*10.1).b),vec4(.48,.28,.16,.08));
}

void fragment() {
	bool water = surface == WATER;
	bool blast = surface == BLAST;
	float r = length(q);
	vec3 ambient = mix(vec3(1),vec3(.11,.18,.27),night);
	vec3 tint = water ? vec3(.79,.91,1) : (surface == GROUND ? vec3(.48,.3,.16) : vec3(.48,.45,.42));
	tint *= ambient;
	vec3 color;
	float alpha;
	if (id == 0.0) {
		if (water) {
			float foam = turbulence(q*8.0+age*.24);
			float wave = r + .09*(turbulence(q*4.0)-.5) + .11*(foam-.5);
			float crest = 1.0-smoothstep(.0,.066,abs(wave-.86));
			float echo = 1.0-smoothstep(.0,.04,abs(wave-.69));
			color = tint;
			alpha = (.92*crest+.47*echo)*smoothstep(.15,.56,foam);
			alpha += (1.0-smoothstep(.1,.8,r))*smoothstep(.42,.75,foam)*.69;
		} else {
			float pit = r + (turbulence(q*3.0)-.5)*.44;
			float cavity = smoothstep(.18,.34,pit);
			color = mix(vec3(.012),tint*.73,cavity);
			alpha = (1.0-smoothstep(.32,.93,pit))*(1.0-.45*cavity);
		}
	} else if (id <= 10.0) {
		float n = turbulence(q*vec2(1.0,4.0)-vec2(0,age*2.0));
		float width = .77+.22*q.y+(n-.5)*1.3;
		alpha = (1.0-smoothstep(.05,max(.06,width),abs(q.x)))*(1.0-smoothstep(.6,1.0,abs(q.y)));
		alpha *= smoothstep(.24,.62,n)*.9;
		color = (blast ? vec3(.054,.038,.029) : tint)*(.52+n);
	} else if (id <= 20.0) {
		vec2 uv = q + vec2(seed.z*age*.23,-age*.62);
		float n = turbulence(uv)*.67 + turbulence(uv*2.7+vec2(0,age*.57))*.33;
		float density = 1.0-r+(n-.5)*1.37;
		alpha = smoothstep(.02,.59,density)*(1.0-smoothstep(.76,1.0,r));
		color = tint*(.51+n+.21*q.y);
		if (blast) {
			float heat = .65+.52*density+(n-.5)*2.36-age*(.79+seed.z*.38);
			vec3 coal = vec3(.049,.041,.039)*(.42+n*1.7+.3*q.y)*ambient;
			vec3 fire = mix(vec3(.53,.025,.002),vec3(3.2,.49,.015),smoothstep(.12,.77,heat));
			fire += vec3(3.0,3.1,1.1)*smoothstep(.91,1.48,heat);
			color = mix(coal,fire,smoothstep(.0,.36,heat));
		} else {
			alpha *= water ? .23 : .67;
		}
	} else if (id <= 51.0) {
		if (surface == METAL || (blast && seed.z > .4)) {
			color = mix(vec3(4.5,.58,.04),vec3(10,6,1),smoothstep(-.4,.85,q.y));
			alpha = 1.0-smoothstep(.17,1.0,r);
		} else if (water) {
			color = tint*1.55;
			alpha = 1.0-smoothstep(.24,1.0,r);
		} else {
			color = tint*(.07+seed.y*.45);
			alpha = 1.0-smoothstep(.48,.78,r+q.y*seed.z*.37);
		}
	} else {
		color = mix(vec3(9,6,2),vec3(3,.35,.01),smoothstep(.0,.46,r));
		alpha = exp(-r*r*5.8)*(1.0-smoothstep(.72,1.0,r));
	}
	ALBEDO = color;
	ALPHA = clamp(alpha*fade,0.0,1.0);
}
