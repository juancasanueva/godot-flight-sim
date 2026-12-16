shader_type spatial;
render_mode cull_disabled, specular_disabled;

void vertex() {
	float phase = TIME * 8.0 + float(INSTANCE_ID)*4.3;
	float beat = 0.14 + 0.39*smoothstep(-0.2,0.6,sin(phase*0.17));
	VERTEX.y += beat*sin(phase)*abs(VERTEX.x) + 1.8*sin(phase*0.27);
}

void fragment() {
	ALBEDO = COLOR.rgb;
	NORMAL = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
}
