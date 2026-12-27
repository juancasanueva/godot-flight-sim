shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, skip_vertex_transform, shadows_disabled;

// A tall column of smoke over something big that burns: puffs born at fixed times.
uniform sampler2D field : repeat_enable, filter_linear_mipmap;
uniform float night;
uniform vec3 wind = vec3(5.0, 0.0, 1.5);
instance uniform float age;
varying flat vec2 seed;
varying flat float phase;

void vertex() {
	float id = float(INSTANCE_ID);
	seed = fract(vec2(.7548777, .5698403) * (id + 3.));
	float period = 58.;
	float life = mod(age + period * fract(id * .618034), period);
	phase = life / period;
	float angle = id * 2.39996 + phase * 1.3;
	vec3 offset = vec3(cos(angle), 0., sin(angle)) * (3. + 16. * phase) * (.4 + seed.x);
	offset.y = 6. + 330. * (1. - exp(-1.5 * phase));
	offset += wind * life * (.25 + phase);
	vec3 p = (VIEW_MATRIX * vec4(MODEL_MATRIX[3].xyz + offset, 1.)).xyz;
	float turn = id * 1.7 + phase * .8;
	vec2 corner = mat2(vec2(cos(turn), sin(turn)), vec2(-sin(turn), cos(turn))) * VERTEX.xy;
	p.xy += corner * (16. + 118. * phase) * step(life, age);
	VERTEX = p;
}

void fragment() {
	vec2 p = UV * 2. - 1.;
	vec2 uv = seed + .07 * p + vec2(0., phase * .1);
	float noise = dot(vec3(texture(field, uv).r, texture(field, uv * 2.3).g, texture(field, uv * 5.7).b), vec3(.5, .3, .2));
	float body = 1. - length(p) + 1.1 * (noise - .5);
	vec3 smoke = mix(vec3(.028, .026, .025), vec3(.2, .19, .185), phase * .8 + .3 * (noise - .5));
	smoke += vec3(1.4, .42, .07) * smoothstep(.07, 0., phase) * noise;
	ALBEDO = smoke * mix(1., .1, night * smoothstep(0., .06, phase));
	ALPHA = smoothstep(.05, .75, body) * smoothstep(0., .02, phase) * (1. - smoothstep(.35, 1., phase)) * .62;
}
