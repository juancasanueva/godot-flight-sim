shader_type canvas_item;
render_mode unshaded;
// The theatre by night: shaded relief on land, still dark water, a clear coast at every
// scale, streets once they can be told apart, and each side's ground in its colour.

uniform sampler2D near : filter_linear_mipmap, repeat_disable; // Brightness of the relief.
uniform sampler2D near_coast : filter_linear, repeat_disable; // Metres to the coast, land above half.
uniform sampler2D wide : filter_linear_mipmap, repeat_disable;
uniform sampler2D wide_coast : filter_linear, repeat_disable;
uniform sampler2D streets : filter_linear_mipmap, repeat_disable;
uniform sampler2D front : filter_linear, repeat_disable; // 0 ours, 1 theirs.
uniform vec4 near_rect; // West, north, width and height in metres.
uniform vec4 wide_rect;
uniform vec4 street_rect;
uniform vec4 front_rect;
uniform vec2 center;
uniform vec2 extent; // Of the whole picture, in units of the screen.
uniform float scale = 80.0; // Metres per unit.
uniform float tint = 1.0;
uniform vec3 ours : source_color = vec3(.20, .52, .78);
uniform vec3 theirs : source_color = vec3(.84, .22, .17);

vec2 within(vec2 p, vec4 r) {
	return (p - r.xy) / r.zw;
}

float covers(vec2 uv, float edge) {
	vec2 d = min(uv, 1.0 - uv);
	return smoothstep(0.0, edge, min(d.x, d.y));
}

void fragment() {
	vec2 p = center + (UV - .5) * extent * scale;
	vec2 a = within(p, near_rect);
	vec2 b = within(p, wide_rect);
	float close = covers(a, .02);
	float light = mix(texture(wide, b).r, texture(near, a).r, close);
	float coast = mix((texture(wide_coast, b).r - .5) * 3840.0, (texture(near_coast, a).r - .5) * 960.0, close);
	float edge = max(fwidth(p.x), 1.0);
	float land = smoothstep(-edge * .7, edge * .7, coast);

	vec3 water = mix(vec3(.014, .032, .050), vec3(.034, .076, .104), exp(min(coast, 0.0) / 700.0));
	vec3 ground = mix(vec3(.030, .042, .050), vec3(.66, .74, .77), pow(light, 1.45));
	float city = texture(streets, within(p, street_rect)).r * covers(within(p, street_rect), .01);
	ground += vec3(.42, .50, .56) * city * mix(.85, .5, smoothstep(12.0, 70.0, scale));

	vec2 f = within(p, front_rect);
	float side = texture(front, clamp(f, .008, .992)).r * 2.0 - 1.0;
	float held = tint * covers(f + .03, .10);
	float whose = smoothstep(-.10, .10, side);
	vec3 flag = mix(ours, theirs, whose);
	float close_to_front = exp(-abs(side) * 3.2);
	float deep = (.15 + .26 * close_to_front) * held;
	ground = mix(ground, flag * (.05 + light * 1.65), deep * 1.3);
	water = mix(water, flag * .24, deep * .45);

	vec3 color = mix(water, ground, land);
	color += vec3(.30, .42, .50) * (1.0 - smoothstep(edge * .3, edge * 1.5, abs(coast))) * .42;

	// A grid of five nautical miles.
	vec2 g = abs(fract(p / 9260.0 + .5) - .5) * 9260.0;
	color += vec3(.35, .50, .60) * .050 * (1.0 - smoothstep(edge * .3, edge * 1.2, min(g.x, g.y)));

	// The country around the theatre recedes.
	vec2 off = max(vec2(0.0), max(front_rect.xy - p, p - front_rect.xy - front_rect.zw));
	color *= 1.0 - .62 * smoothstep(0.0, 16000.0, length(off));
	color = mix(vec3(.010, .020, .030), color, covers(b, .05));
	COLOR = vec4(color, 1.0);
}
