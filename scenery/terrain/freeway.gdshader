shader_type spatial;
uniform sampler2D grain : filter_linear_mipmap, repeat_enable;

void fragment() {
	float grit = texture(grain, UV / 59.0).b - 0.5;
	vec3 paint = vec3(0.28, 0.255, 0.225);
	if (UV2.y > 0.5) {
		float offset = abs(UV.x);
		float width = max(fwidth(UV.x), 0.025);
		float median = 1.0 - smoothstep(0.14, 0.14 + width, abs(offset - 0.32));
		float verge = 1.0 - smoothstep(0.14, 0.14 + width, abs(offset - UV2.x + 1.55));
		float lane = abs(mod(offset + 1.95, 3.9) - 1.95);
		float dash = 1.0 - smoothstep(0.09, 0.09 + width, lane);
		dash *= step(1.0, offset) * step(offset, UV2.x - 3.0) * step(mod(UV.y, 12.0), 4.1);
		float fade = min(1.0, 0.27 / width);
		paint = vec3(0.125, 0.123, 0.118) + 0.02 * sin(offset * 3.22);
		paint = mix(paint, vec3(0.85, 0.61, 0.13), fade * median);
		paint = mix(paint, vec3(0.84, 0.81, 0.74), fade * max(dash, verge));
	}
	ALBEDO = paint * (1.0 + 0.48 * grit);
	ROUGHNESS = 0.82;
}
