shader_type spatial;
render_mode unshaded, fog_disabled, depth_draw_never, cull_disabled;
uniform sampler2D field : repeat_enable, filter_linear;
uniform sampler2D depth : hint_depth_texture, repeat_disable, filter_nearest;
uniform vec3 sun;
uniform float night;
uniform float drift;
uniform float storm;
uniform float flash;
uniform vec3 strike;
uniform float bow;

#include "res://sky/cover.gdshaderinc"

void vertex() {
	POSITION = vec4(VERTEX.xy,1.0,1.0);
}

// Spectral bands centred on the antisolar point, red on the outside of
// the primary bow and violet on the outside of the fainter secondary.
vec3 spectrum(float angle, vec3 centers, float width) {
	vec3 offset = (angle-centers)/width;
	return exp(-offset*offset);
}

void fragment() {
	float z = textureLod(depth,SCREEN_UV,0.0).r;
	vec4 hit = INV_PROJECTION_MATRIX * vec4(SCREEN_UV*2.0-1.0,z,1.0);
	vec3 dir = mat3(INV_VIEW_MATRIX)*normalize(hit.xyz);
	vec3 eye = CAMERA_POSITION_WORLD*0.001;
	float limit = min(12.0,0.001*length(hit.xyz)/max(hit.w,0.000001));
	float dy = abs(dir.y) < 0.0001 ? 0.0001 : dir.y;
	vec2 bounds = (vec2(0.0,1.59)-eye.y)/dy;
	float near_km = max(0.08,min(bounds.x,bounds.y));
	float far_km = min(limit,max(bounds.x,bounds.y));
	if (far_km <= near_km) { discard; }

	// Keep the sample lattice fixed as depth changes. Stretching a small
	// set of jittered taps to each surface makes the horizon shimmer.
	float ds = 0.5;
	float column = 0.0;
	float illuminated = 0.0;
	for (int i=0; i<24; i++) {
		float start = near_km + float(i)*ds;
		if (start >= far_km) { break; }
		float span = ds*smoothstep(0.0,ds,far_km-start);
		float t = start + 0.5*ds;
		vec3 p = eye + dir*t;
		// Mirror local_rain_at: the shower starts at the cloud belly
		// and falls west with the nearby streaks.
		vec2 q = p.xz + vec2(drift*0.013,0.0) + vec2(0.16,-0.06)*(1.35-p.y);
		float cell = rain_band(q)*mix(0.15,1.0,front_strength(q));
		if (cell <= 0.15) { continue; }
		float core = smoothstep(0.15,0.31,cell)*(0.22+0.78*cell);
		float base = 1.0-smoothstep(1.18,1.59,p.y);
		// Stretched filaments inside broader veils. Only the detail falls;
		// the footprint stays attached to the drifting cloud bank.
		float veil = noise3(vec3(q.x*6.0,p.y*0.45,q.y*6.0));
		float strands = noise3(vec3(q.x*32.0,p.y*1.1+drift*0.023,q.y*32.0));
		float density = 0.22 + 1.55*smoothstep(0.22,0.81,veil*0.66+strands*0.34);
		float mass = span*core*core*density*base*(1.0-smoothstep(6.0,12.0,t));
		column += mass;
		if (flash > 0.0) {
			vec2 offset = p.xz - strike.xz;
			illuminated += mass*exp(-dot(offset,offset)*0.46);
		}
	}
	float facing = dot(dir,sun);
	float opacity = 1.0-exp(-column*storm*0.68);
	vec3 tint = mix(vec3(0.18,0.24,0.34),vec3(0.038,0.057,0.093),smoothstep(-0.75,0.45,facing));
	tint *= (1.0-0.90*night)*(1.0-0.48*storm);
	tint += vec3(0.24,0.31,0.52)*flash*(0.1+illuminated/max(column,0.001));
	vec3 arc = vec3(0.0);
	if (bow > 0.0 && facing < -0.5) {
		float angle = degrees(acos(clamp(-facing,0.0,1.0)));
		vec3 primary = spectrum(angle,vec3(42.15,41.25,40.31),0.89);
		vec3 secondary = spectrum(angle,vec3(50.7,51.9,53.1),1.2);
		float light = bow*smoothstep(0.05,1.8,far_km-near_km);
		arc = light*(0.48+0.52*smoothstep(0.0,1.0,column))*(primary*0.21 + secondary*0.044);
		arc += light*vec3(0.018,0.021,0.029)*(1.0-smoothstep(39.3,42.4,angle));
	}
	// Keep the narrow bow additive over both bright clouds and dark terrain.
	ALPHA = max(opacity,min(0.08,length(arc)));
	ALBEDO = tint + arc/max(ALPHA,0.001);
}
