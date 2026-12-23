// Light of a cockpit that was baked by models/interior/cockpit_light.py: what the sky gives
// each place from five sides, what other surfaces pass on, and the lamps. The sun and its
// shadows are live. craft.gd sets the sheets; places are metres in the cockpit.

// --- Baked, with the second UV set. Colours are stored as square roots.
uniform sampler2D sky_map : filter_linear_mipmap_anisotropic, repeat_disable; // Alpha: share from above.
uniform sampler2D sky_sides : filter_linear_mipmap, repeat_disable; // Left, right, front, rear.
uniform sampler2D bounce_map : filter_linear_mipmap, repeat_disable;
uniform sampler2D bounce_sides : filter_linear_mipmap, repeat_disable;
uniform sampler2D lamps_map : filter_linear_mipmap, repeat_disable; // Alpha: 1 in the open, 0 in a corner.

// --- Live, set by craft.gd.
uniform sampler2D skylight : filter_nearest, repeat_disable; // Sky seen up, left, right, front, rear.
uniform sampler2D shade_map : filter_nearest, repeat_disable; // Height of what the sun meets first.
global uniform vec3 pit_sun; // Its direction, or zero.
global uniform vec3 pit_sun_light;
global uniform vec3 pit_lamps; // Light of the lamps.
global uniform mat4 pit_shade; // Cockpit to the sheet of the shadows.
global uniform mat3 pit_frame; // World to cockpit.
global uniform vec3 pit_eye;

// The eye gets used to the shade inside: how much brighter it sees that than the outside.
const float USED = 3.3;
const float DEEPER = 0.22; // And more so in the corners, as a picture made of several exposures does.
const float PALER = 0.45; // Clouds and haze take blue out of the sky.
const float SHADE_SIDE = 1536.0; // SHEET of craft.gd.
const vec3 BRIGHT = vec3(0.30, 0.55, 0.15);

varying flat mat3 sky_a; // Up, left, right.
varying flat mat3 sky_b; // Front, rear.
varying float open_sun;

vec3 side_of_sky(int i) {
	vec3 seen = textureLod(skylight, vec2((float(i) + 0.5) / 5.0, 0.5), 0.0).rgb;
	return mix(seen, vec3(dot(seen, BRIGHT)), PALER);
}

#define SEE_SKY sky_a = mat3(side_of_sky(0), side_of_sky(1), side_of_sky(2)); sky_b = mat3(side_of_sky(3), side_of_sky(4), vec3(0.0));

float hash(vec2 p) {
	return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715))));
}

// How much higher than a surface the first thing under the sun is, metres; negative for open sky.
// `spot` is a place of the surface on the sheet of the shadows and `slope` how it rises there.
float above(vec3 spot, vec2 slope, vec2 away) {
	vec2 texel = (floor((spot.xy + away) * SHADE_SIDE) + 0.5) / SHADE_SIDE;
	vec4 found = texelFetch(shade_map, ivec2(clamp(texel, 0.0, 0.9999) * SHADE_SIDE), 0);
	float own = spot.z + clamp(dot(slope, texel - spot.xy), -0.02, 0.02);
	return found.g > 0.5 ? found.r - found.b - own : -9.0;
}

// Share of the sun that reaches a place. The edge widens with the distance to what casts it.
float sun_open(vec3 at, vec3 n, float noise) {
	float facing = dot(n, pit_sun);
	if (facing <= 0.0) {
		return 0.0;
	}
	at += n * 0.0022;
	vec3 spot = (pit_shade * vec4(at, 1.0)).xyz; // Sheet, and metres toward the sun.
	vec3 across = vec3(pit_shade[0].x, pit_shade[1].x, pit_shade[2].x);
	vec3 down = vec3(pit_shade[0].y, pit_shade[1].y, pit_shade[2].y);
	float scale = length(across); // Sheet widths per metre.
	vec2 slope = -vec2(dot(n, across), dot(n, down)) / (max(facing, 0.1) * scale * scale);
	float turn = noise * TAU;
	float bias = 0.0025;
	float height = 0.0;
	float count = 0.0;
	for (int i = 0; i < 5; i++) {
		float a = turn + float(i) * 2.399963;
		float r = 0.0075 * sqrt((float(i) + 0.5) / 5.0);
		float h = above(spot, slope, vec2(cos(a), sin(a)) * r * scale);
		if (h > bias) {
			height += h;
			count += 1.0;
		}
	}
	if (count < 0.5 || count > 4.5) {
		return count < 0.5 ? 1.0 : 0.0; // Far from any edge, as most of the cockpit is.
	}
	// Never finer than the sheet, or its pixels show as teeth.
	float spread = clamp(height / count * 0.0125, 1.5 / (SHADE_SIDE * scale), 0.008);
	float lit = 0.0;
	for (int i = 0; i < 9; i++) {
		float a = turn + float(i) * 2.399963;
		float r = spread * sqrt((float(i) + 0.5) / 9.0);
		lit += step(above(spot, slope, vec2(cos(a), sin(a)) * r * scale), bias);
	}
	return lit / 9.0;
}

// Light that arrives at a place from everywhere but the sun. `plain` is the way its surface
// faces, `n` the way its relief does, and `mirrored` where the eye looks in it.
void baked_light(vec2 at, vec3 plain, vec3 n, vec3 mirrored, out vec3 ambient, out vec3 reflected, out float open_corner) {
	vec4 total = texture(sky_map, at);
	vec4 shares = texture(sky_sides, at);
	vec4 passed = texture(bounce_map, at);
	vec4 passed_shares = texture(bounce_sides, at);
	vec4 lamp = texture(lamps_map, at);
	vec3 sky = total.rgb * total.rgb;
	vec3 seen = sky_a * vec3(total.a, shares.r, shares.g) + sky_b * vec3(shares.b, shares.a, 0.0);
	// The sun reaches this place by way of others: squares of its parts, each toward one side.
	vec3 plus = max(pit_sun, vec3(0.0)) * pit_sun;
	vec3 minus = min(pit_sun, vec3(0.0)) * pit_sun;
	float toward = passed.a * plus.y + dot(passed_shares, vec4(minus.x, plus.x, minus.z, plus.z));
	vec3 bounce = passed.rgb * passed.rgb * pit_sun_light * 1.5 * toward;
	// Relief that leans toward the brighter side catches more.
	float right = shares.g * dot(sky_a[2], BRIGHT) - shares.r * dot(sky_a[1], BRIGHT);
	float up = total.a * dot(sky_a[0], BRIGHT);
	float back = shares.a * dot(sky_b[1], BRIGHT) - shares.b * dot(sky_b[0], BRIGHT);
	vec3 from = vec3(right, up, back) / (dot(seen, BRIGHT) + 0.0001);
	float lean = clamp(1.0 + 1.5 * dot(n - plain, from), 0.35, 1.9);
	float used = USED * pow(max(total.g * total.g, 0.003), -DEEPER);
	ambient = (sky * seen * lean + bounce) * used + lamp.rgb * lamp.rgb * pit_lamps;
	open_corner = lamp.a;
	// How much of each side of the sky is clear, and what of it shows in the surface.
	vec4 way = vec4(-plain.x, plain.x, -plain.z, plain.z);
	vec4 clear = clamp(total.g * total.g * shares / max(0.125 + 0.375 * way * abs(way), vec4(0.07)), vec4(0.0), vec4(1.0));
	float above = clamp(total.g * total.g * total.a / max(0.125 + 0.375 * plain.y * abs(plain.y), 0.07), 0.0, 1.0);
	vec3 more = max(mirrored, vec3(0.0)) * mirrored;
	vec3 less = min(mirrored, vec3(0.0)) * mirrored;
	reflected = (sky_a * vec3(above * more.y, clear.r * less.x, clear.g * more.x) + sky_b * vec3(clear.b * less.z, clear.a * more.z, 0.0)) * used;
	reflected += ambient * 0.18; // The rest mirrors the cockpit.
}

// The lamps are baked; only the sun is left.
void sun_on(vec3 n, vec3 to_sun, vec3 to_eye, float rough, vec3 base, vec3 beam, out vec3 diffuse, out vec3 shine) {
	vec3 h = normalize(to_sun + to_eye);
	float nl = max(dot(n, to_sun), 0.0);
	float nv = max(dot(n, to_eye), 0.001);
	float nh = max(dot(n, h), 0.0);
	float a = rough * rough;
	float a2 = max(a * a, 0.0004);
	float d = nh * nh * (a2 - 1.0) + 1.0;
	float mask = 0.5 / mix(2.0 * nl * nv, nl + nv, a);
	vec3 fresnel = base + (1.0 - base) * pow(1.0 - max(dot(to_sun, h), 0.0), 5.0);
	diffuse = beam * nl / PI;
	shine = beam * nl * a2 / (PI * d * d) * mask * fresnel;
}
