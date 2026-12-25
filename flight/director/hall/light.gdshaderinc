// The light of Hangar 07 as models/hangar/hall_light.py worked it out: lamps, daylight, sun and open
// doors, one in each channel. stage.gd sets their colours and strengths. Places are metres in the hangar.
uniform mat4 glow; // Colour and strength of each part, for baked roots.
uniform mat4 shine; // The same for the panoramas.
uniform sampler2D views : filter_linear_mipmap, repeat_enable; // What each part looks like all around.

uniform sampler2D spots : filter_linear_mipmap, repeat_enable; // Plain noise.

const vec3 EYE = vec3(0.0, 0.4, 0.0); // Where the panoramas were taken.
const vec3 NEAR_CORNER = vec3(-20.0, -2.0, -23.4);
const vec3 FAR_CORNER = vec3(20.0, 11.6, 24.0);
const vec3 BRIGHT = vec3(0.2126, 0.7152, 0.0722);

vec3 baked(vec4 roots) {
	return (glow * (roots * roots)).rgb;
}

vec2 around(vec3 way) {
	return vec2(0.5 + atan(way.x, -way.z) / TAU, acos(clamp(normalize(way).y, -1.0, 1.0)) / PI);
}

// The hall as it shows in a surface: the ray is followed to the walls, floor or roof.
vec4 hall_seen(vec3 at, vec3 way, float rough) {
	vec3 slow = mix(way, vec3(0.0001), lessThan(abs(way), vec3(0.0001)));
	vec3 far = max((NEAR_CORNER - at) / slow, (FAR_CORNER - at) / slow);
	vec3 hit = at + way * max(min(far.x, min(far.y, far.z)), 0.0);
	return textureLod(views, around(hit - EYE), clamp(log2(1.0 + rough * rough * 260.0), 0.0, 7.0));
}

// How relief turns the light of its face brighter or darker: more comes from where the hall is bright.
float leaning(vec3 at, vec3 plain, vec3 n) {
	float before = dot((shine * hall_seen(at, plain, 1.0)).rgb, BRIGHT);
	float after = dot((shine * hall_seen(at, n, 1.0)).rgb, BRIGHT);
	return clamp((after + 0.004) / (before + 0.004), 0.45, 1.8);
}

float grain(vec2 p) {
	return textureLod(spots, (p + 0.5) / 256.0, 0.0).r;
}

float clouds(vec2 p) {
	vec2 k = floor(p);
	vec2 f = p - k;
	return textureGrad(spots, (k + f * f * (3.0 - 2.0 * f) + 0.5) / 256.0, dFdx(p) / 256.0, dFdy(p) / 256.0).r;
}
