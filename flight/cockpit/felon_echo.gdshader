shader_type canvas_item;
render_mode unshaded;
// What the ground sends back to the radars of the Su-57 on their round scope, heading up: slopes that
// face the jet and built-up land, in the coarse cells of the beam. The charts are those of basemap.gdshader.
uniform sampler2D bay : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D peninsula : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D north_height : filter_linear, repeat_disable;
uniform sampler2D south_height : filter_linear, repeat_disable;
uniform vec4 bounds;
uniform vec4 world; // Corner and size of the charts, metres.
uniform vec3 own; // East, south and height of the jet.
uniform float span = 10000.0; // Metres from the hub to the rim.
uniform float turn; // Heading, and where the beam stands, clockwise from the nose.
uniform float beam;

vec2 chart(vec2 at) {
	return bounds.xy + (at - world.xy) / world.zw * bounds.zw;
}

float height(vec2 at) {
	vec2 uv = chart(at);
	bool south = uv.y > 1.0;
	if (south) {
		uv.y = (uv.y - 1.0) / 0.4;
	}
	vec2 border = min(uv, 1.0 - uv);
	if (min(border.x, border.y) < 0.0) {
		return -16.0;
	}
	vec2 elev = south ? textureLod(south_height, uv, 0.0).rg : textureLod(north_height, uv, 0.0).rg;
	return dot(elev, vec2(256.0, 1.0)) * (255.0 / 16.0) - 16.0;
}

float built(vec2 at, float blur) {
	vec2 uv = chart(at);
	bool south = uv.y > 1.0;
	if (south) {
		uv.y = (uv.y - 1.0) / 0.4;
	}
	vec3 seen = south ? textureLod(peninsula, uv, blur).rgb : textureLod(bay, uv, blur).rgb;
	// Roofs and streets are pale and gray, woods and fields are neither.
	float gray = 1.0 - (max(seen.r, max(seen.g, seen.b)) - min(seen.r, min(seen.g, seen.b))) * 5.0;
	return smoothstep(0.10, 0.42, dot(seen, vec3(0.34))) * clamp(gray, 0.0, 1.0);
}

float hash(vec2 cell) {
	return fract(sin(dot(cell, vec2(12.9898, 78.233))) * 43758.5453);
}

void fragment() {
	vec2 at = UV * 2.0 - 1.0;
	float r = length(at);
	if (r > 1.0) {
		discard;
	}
	float angle = atan(at.x, -at.y);
	// The cells of the picture are fixed on the ground, so that echoes do not boil.
	mat2 spin = mat2(vec2(cos(turn), sin(turn)), vec2(-sin(turn), cos(turn)));
	vec2 place = own.xy + spin * at * span;
	float cell = span / 150.0;
	vec2 grid = floor(place / cell);
	place = (grid + 0.5) * cell;
	vec2 away = normalize(place - own.xy + 0.01);
	float here = height(place);
	float slope = height(place + away * cell * 1.5) - height(place - away * cell * 1.5);
	float land = smoothstep(0.5, 3.0, here);
	float grain = hash(grid);
	float echo = land * (smoothstep(0.02, 0.30, slope / (cell * 3.0)) + 0.72 * built(place, 1.5));
	echo += (grain - 0.5) * 0.42;
	echo += smoothstep(0.055, 0.0, r) * (0.35 + grain); // Clutter around the jet itself.
	float age = fract((beam - angle) / TAU);
	float glow = mix(1.0, 0.58, age);
	vec3 strong = vec3(0.93, 0.85, 0.13);
	vec3 weak = vec3(0.70, 0.74, 0.42);
	vec3 seen = mix(weak * 0.62, strong, smoothstep(0.60, 0.80, echo)) * step(0.52, echo) * glow;
	// The beam and the light that it leaves behind.
	seen += vec3(0.10, 0.55, 0.26) * (0.24 * exp(-age * 16.0) + 0.55 * smoothstep(0.0035, 0.0, age));
	seen += vec3(0.006, 0.020, 0.014);
	COLOR = vec4(seen, 1.0);
}
