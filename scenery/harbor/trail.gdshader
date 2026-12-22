shader_type spatial;
render_mode unshaded, cull_disabled;

uniform sampler2D field : repeat_enable, filter_linear_mipmap;
uniform float night;
uniform vec3 churn = vec3(0.46, 0.83, 0.83);
varying vec2 world;
#include "res://scenery/harbor/swell.gdshaderinc"

void vertex() {
	world = VERTEX.xz;
	VERTEX.y = 0.19 + surface_height(world, CAMERA_POSITION_WORLD);
}

void fragment() {
	float phase = fract(sea_time / 36.0);
	vec2 flow = tidal_flow(world)*36.0;
	vec2 current = world - flow*phase;
	vec2 next = world - flow*fract(phase+0.5);
	float blend = abs(phase*2.0-1.0);
	vec2 eddy = mix(texture(field,current/2600.0).rb,texture(field,next/2600.0).rb,blend);
	float bubbles = mix(texture(field,current/460.0).b,texture(field,next/460.0).b,blend);
	float radius = abs(UV.x*2.0-1.0 + (eddy.x-0.5)*0.43);
	float turbulence = smoothstep(0.35,1.43,bubbles+eddy.y);
	float foam = 1.0 - smoothstep(0.1,0.89,radius);
	ALBEDO = mix(churn,vec3(0.032,0.11,0.15),night);
	ALPHA = foam * (0.2+0.65*turbulence) * (1.0-smoothstep(0.0,1.0,UV.y));
}
