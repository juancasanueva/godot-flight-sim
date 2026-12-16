shader_type spatial;
uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform float night;
uniform float wetness;
uniform bool hardware = false;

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
	if (hardware) {
		ALBEDO = COLOR.rgb;
		EMISSION = COLOR.rgb * night * (1.0 - COLOR.a) * 7.5;
		ROUGHNESS = 0.82;
	} else {
		ALBEDO = paint * (1.0 + 0.48 * grit) * (1.0 - 0.4 * wetness);
		ROUGHNESS = mix(0.82, 0.24, wetness);
		// Arc length in UV.y tracks each elevated deck independently.
		// The lamp arms reach 3.84 m in from the right kerb every 68 m.
		vec2 gap = vec2(UV.x - UV2.x + 3.84, mod(UV.y - 52.0 + 34.0, 68.0) - 34.0);
		vec2 spread = gap / vec2(12.0, 14.0 + wetness * 8.0);
		float pool = exp(-dot(spread, spread));
		EMISSION = paint * vec3(1.0, 0.68, 0.32) * pool * night * UV2.y;
	}
}
