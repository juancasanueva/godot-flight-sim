shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, fog_disabled;

uniform sampler2D screen : hint_screen_texture, filter_linear, repeat_disable;
uniform sampler2D field : filter_linear, repeat_enable;
uniform float time;
uniform float intensity;
uniform float smoke;
uniform float night;

void fragment() {
	vec2 p = UV*2.0-1.0;
	vec2 curl = texture(field, p*.089 + time*vec2(.17, .29)).rb-.5;
	float eddy = texture(field, p*.27 + curl*.12 + time*.33).g;
	float r = length(p);
	float star = pow(abs(cos(3.0*atan(p.y, p.x+.0001) + 1.4*curl.x + time*16.0)), 9.0);
	float flame = exp(-r*(9.0-4.8*star)) * (1.15+curl.y);
	float heat = (1.0-smoothstep(.03, .81, r))*smoke;
	vec3 scene = texture(screen, SCREEN_UV+curl*heat*.009).rgb;
	float cloud = (1.0-smoothstep(.12, .98, length(p+curl*.23))) * smoothstep(.16,.88,eddy);
	vec3 soot = mix(vec3(.39,.37,.34),vec3(.048,.046,.039),night);
	vec3 color = mix(scene, soot, .56*cloud*smoke);
	ALBEDO = color + intensity * (vec3(7.5, 2.4, .21)*flame + vec3(8.0,7.3,4.0)*exp(-r*r*160.0));
	ALPHA = (1.0-smoothstep(.54,.96,r))*max(smoke,intensity);
}
