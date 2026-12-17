shader_type spatial;
render_mode cull_disabled, depth_draw_never, skip_vertex_transform, shadows_disabled;

uniform sampler2D field : repeat_enable, filter_linear_mipmap;
uniform float time_since_launch;
uniform float stroke;
varying flat float age;
varying flat vec2 seed;

void vertex() {
	float id = float(INSTANCE_ID);
	seed = fract(vec2(.7548777, .5698403) * (id + 7.0));
	float distance = stroke * (id + seed.x) / 96.0;
	// Each port starts venting as the accelerating shuttle clears it.
	age = time_since_launch - sqrt(distance / 23.0);
	float t = clamp(age, 0.0, 2.8);
	vec3 vent = vec3((seed.x - .38) * t * 2.5, .15 + t * (.45 + seed.y), -distance);
	vec3 eye = (MODELVIEW_MATRIX * vec4(vent, 1.0)).xyz;
	VERTEX = eye + vec3(VERTEX.xy * vec2(1.35, 1.0) * (1.2 + t * 2.1), 0.0);
	NORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	vec2 uv = UV * .25 + seed + vec2(0,age * .11);
	float density = texture(field,uv).r * .7 + texture(field,uv*3.1).g * .3;
	float rim = length(UV-.5) * 2.0;
	float fade = smoothstep(0.0,.22,age) * (1.0-smoothstep(.35,2.7,age));
	ALBEDO = vec3(.82,.88,.95);
	ALPHA = .48 * fade * (1.0-smoothstep(.0,.56+density*.47,rim)) * smoothstep(.19,.67,density);
}
