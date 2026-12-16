shader_type spatial;
render_mode cull_front, unshaded, fog_disabled, depth_draw_never, blend_add;

uniform sampler2D instruments : source_color, filter_linear, repeat_disable;
uniform vec3 sun;

varying vec3 local;
void vertex() {
	local = VERTEX;
}

void fragment() {
	vec3 ray = -(INV_VIEW_MATRIX * vec4(VIEW,0.0)).xyz;
	float light = max(dot(ray,sun),0.0);
	float flare = pow(light,20.0) * 0.1 + pow(light,370.0) * 0.33;
	float edge = 1.0 - abs(dot(VIEW, NORMAL));
	vec2 p = normalize(local).xy;
	// Scattered arcs catch the light as the sun moves across the bubble.
	vec2 scratch = vec2(length(p-vec2(0.13,-0.41)),length(p+vec2(0.2,0.09)));
	vec2 grooves = sin(scratch*vec2(840.0,720.0) + 2.4*sin(scratch*107.0));
	float scuffs = pow(max(0.0,grooves.x*grooves.y),4.0);
	vec3 sky = vec3(0.42,0.68,1.0) * (0.008 + edge*edge*0.49);
	vec3 shine = vec3(1.0,0.72,0.4) * (flare + scuffs*(0.01+0.19*pow(light,4.0)));
	vec2 uv = vec2(0.5-p.x*0.65, (p.y-0.09-p.x*p.x*0.14)*3.2);
	vec4 dials = texture(instruments, uv);
	float fade = smoothstep(0.0,0.2,uv.y)*(1.0-smoothstep(0.77,1.0,uv.y));
	ALBEDO = sky + shine + dials.rgb * (0.046 * dials.a * fade * step(local.z,0.0));
	ALPHA = 1.0;
}
