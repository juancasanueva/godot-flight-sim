shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, skip_vertex_transform;

uniform sampler2D field : repeat_enable, filter_linear_mipmap;
instance uniform float age;
varying flat vec2 seed;
varying flat float phase;
varying flat float flame;

void vertex() {
	float id = float(INSTANCE_ID);
	seed = fract(vec2(.7548777, .5698403) * (id+9.));
	flame = step(40.,id);
	float period = mix(7.7,1.05,flame) * (.8+.4*seed.x);
	float life = mod(age + period*seed.y,period);
	phase = life / period;
	float angle = id*2.39996 + phase;
	vec3 offset = vec3(cos(angle),0.,sin(angle))*(2.+3.*seed.x);
	offset += vec3(3.2, 9.+seed.x*2., -.73) * life;
	vec3 p = (VIEW_MATRIX * vec4(MODEL_MATRIX[3].xyz + offset,1.)).xyz;
	vec2 size = mix(vec2(10.+life*4.2),vec2(6.5,12.)*(1.-phase*.53),flame);
	p.xy += VERTEX.xy * size * step(life, age);
	VERTEX = p;
}

void fragment() {
	vec2 p = UV*2.-1.;
	vec2 uv = seed + .012*(p + vec2(0.,phase*2.));
	float noise = dot(vec3(texture(field,uv).r, texture(field,uv*2.3).g,
		texture(field,uv*5.7).b),vec3(.5,.3,.2));
	float heat = 1.-length(p) + .98*(noise-.5) - .45*phase;
	vec3 fire = mix(vec3(1.,.04,.002),vec3(6.,2.1,.14),smoothstep(.2,.8,heat));
	vec3 smoke = mix(vec3(.016,.013,.012),vec3(.18,.16,.15),noise*phase);
	ALBEDO = mix(smoke,fire,flame);
	float opacity = smoothstep(0.,.07,phase) * (1.-smoothstep(.45,1.,phase));
	ALPHA = smoothstep(.02,.58,heat) * opacity * mix(.65,.94,flame);
}
