shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, skip_vertex_transform;

uniform sampler2D field : repeat_enable, filter_linear;
uniform float speed;
uniform float strength;
uniform float night;
varying float opacity;

void vertex() {
	float id = float(INSTANCE_ID);
	float side = mod(id,2.0)*2.0-1.0;
	vec3 seed = fract(vec3(0.75488,0.321,0.56984)*id);
	float t = fract(TIME*3.1 + seed.x);
	float arc = t*(1.0-t);
	vec3 p = vec3(side*(1.38+seed.y*t*4.4), -1.90+arc*(1.8+seed.z*5.8), 1.7+speed*t*0.26);
	float size = (0.54 + t*2.7)*(0.48+seed.y);
	VERTEX = (VIEW_MATRIX*MODEL_MATRIX*vec4(p,1.0)).xyz + VERTEX*size;
	opacity = strength*(1.0-t)*0.34;
}

void fragment() {
	float rim = length(UV*2.0-1.0);
	float mist = texture(field,UV*0.051).b;
	ALBEDO = mix(vec3(0.66,0.74,0.83),vec3(0.10,0.19,0.31),night);
	ALPHA = opacity*(1.0-smoothstep(0.16,1.0,rim))*(0.35+mist);
}
