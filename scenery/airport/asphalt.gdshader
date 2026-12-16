shader_type spatial;
uniform float span;
uniform bool taxi;
uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
uniform float night;
void fragment() {
	vec2 m = (UV-0.5)*vec2(taxi?22.0:61.0,span);
	float x = abs(m.x);
	float y = span*0.5-abs(m.y);
	float texture_grain = texture(grain,m*0.02).b-0.5;
	float panel = step(0.984,fract(m.y/6.0))*0.041;
	vec3 asphalt = vec3(0.133,0.141,0.152) + texture_grain*0.075 - panel;
	float aa = max(fwidth(m.x),0.015);
	if (taxi) {
		float stripe = 1.0-smoothstep(0.12,0.12+aa,x);
		ALBEDO = mix(asphalt*1.35,vec3(0.98,0.56,0.055),stripe);
	} else {
		float rubber = exp(-0.15*(x-3.5)*(x-3.5)) * exp(-abs(y-365.0)*0.004);
		asphalt *= 1.0-0.57*rubber;
		float line = 1.0-smoothstep(0.49,0.49+aa,x);
		line *= step(24.0,mod(y,60.0))*step(82.0,y);
		line = max(line,1.0-smoothstep(0.4,0.4+aa,abs(x-29.0)));
		if (y>7.0 && y<44.0 && x<26.0) {
			line = max(line,step(1.38,mod(x,3.3)));
		}
		if (y>110.0 && y<780.0 && mod(y-110.0,150.0)<25.0 && x>9.0 && x<16.0) {
			line = max(line,step(0.8,mod(x,2.4)));
		}
		if (y>300.0 && y<348.0 && abs(x-12.0)<4.0) { line = 1.0; }
		ALBEDO = mix(asphalt,vec3(0.87,0.86,0.78),line);
	}
	EMISSION = ALBEDO * night * 0.075;
	ROUGHNESS = 0.86;
}
