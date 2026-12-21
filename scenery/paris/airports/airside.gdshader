shader_type spatial;

uniform sampler2D chart : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
uniform bool taxi = true;
uniform float night;
uniform float wetness;
uniform vec3 contact;
varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec4 paint = texture(chart, UV);
	if (paint.a < 0.45) { discard; }
	vec2 p = world.xz;
	float detail = texture(grain, p * 0.13).b - 0.5;
	float stain = texture(grain, p * .007).b - 0.5;
	// Expansion joints in the concrete follow the airport grid.
	vec2 grid = mat2(vec2(.9966, .082), vec2(-.082, .9966)) * p / 6.0;
	vec2 line = abs(fract(grid + 0.5) - 0.5);
	float joint = 1.0 - smoothstep(.003, .012 + fwidth(grid.x), min(line.x, line.y));
	float concrete = smoothstep(.22, .36, paint.b);
	float water = wetness * clamp(.82 + stain + .26 * detail, 0.0, 1.0);
	ALBEDO = paint.rgb * (1.0 + detail * .32 + stain * .24 - water * .52);
	ALBEDO *= 1.0 - concrete * joint * .24 / (1.0 + length(fwidth(p)));
	if (contact.y > 0.0) {
		vec2 gap = (world.xz - contact.xz) * vec2(.18, .27);
		ALBEDO *= 1.0 - .54 * exp(-dot(gap, gap) - max(0.0, contact.y - world.y - 2.0) * .32);
	}
	ROUGHNESS = mix(.86, .12, water);
	EMISSION = ALBEDO * night * (.07 + .22 * concrete);
}
