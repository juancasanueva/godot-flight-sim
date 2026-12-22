shader_type spatial;
render_mode cull_front, unshaded, fog_disabled, depth_draw_never, blend_add;
#include "res://flight/cockpit/steady.gdshaderinc"

uniform sampler2D instruments : source_color, filter_linear, repeat_disable;
uniform bool falcon = false; // A modelled cockpit, first made for the F-16.
uniform vec2 monitor = vec2(0.235, -0.396); // Middle of its right display.
uniform vec3 sun;
uniform vec3 eye;
uniform sampler2D outside : hint_screen_texture, filter_linear, repeat_disable;
uniform float travel;
uniform float airspeed;
uniform float rain;
uniform float dust;

varying vec3 local;
void vertex() {
	HOLD_STEADY
	local = VERTEX;
	// Keep the glass outside the deeper F-16C tub so the pedals and
	// consoles occlude its reflections, grit and rain.
	if (falcon) {
		VERTEX *= 2.0;
	}
}

// The glass carries the water even during free look. A sample stores the
// local slope of the water lens in xy and its coverage in z.
vec3 drop_seed(vec2 cell) {
	vec3 v = fract(cell.xyx * vec3(0.1031, 0.1030, 0.0973));
	v += dot(v, v.yxz + 33.33);
	return fract((v.xxy + v.yzz) * v.zyx);
}

vec3 lens(vec2 offset, float radius, float pixel, float amount) {
	vec2 q = offset / radius;
	float aa = min(0.85, 0.62 * pixel / radius);
	float mask = 1.0 - smoothstep(1.0 - aa, 1.0 + aa, length(q));
	return vec3(q, mask * amount * min(1.0, radius / pixel));
}

// Surface tension pins small beads. They collect, swell and release at
// independent intervals instead of scrolling over the glass as one sheet.
vec3 beads(vec2 sheet, float scale, float pixel, float flow) {
	vec2 grid = sheet * scale;
	vec3 seed = drop_seed(floor(grid));
	float age = fract(travel * (0.66 + seed.x) + seed.y * 7.0);
	float wet = smoothstep(0.0, 0.18, age) * (1.0 - smoothstep(0.85, 1.0, age));
	float size = (0.054 + 0.142 * seed.z * seed.z) * (0.68 + age * 0.32);
	vec2 offset = fract(grid) - 0.19 - seed.xy * 0.62;
	offset.x += offset.y * (seed.y - 0.5) * 0.4;
	offset.y *= 0.92;
	float coverage = smoothstep(0.0, 0.23, rain - seed.x * 0.72 + 0.12);
	return lens(offset, size, pixel * scale, wet * coverage * (1.0 - 0.46 * flow));
}

// x crosses the stream; y runs downstream. A narrow, broken wake follows
// the same curved path as its parent, with small pearls along the tail.
vec3 rivulet(vec2 sheet, float spacing, float pixel, float flow, float weight) {
	float lane = floor(sheet.x);
	float slip = drop_seed(vec2(lane, 4.7)).x;
	float distance_run = travel * mix(0.22, 0.83, flow) * (0.58 + 0.76 * slip);
	float along = sheet.y - distance_run;
	vec2 grid = vec2(sheet.x, along * 5.2 + slip * 7.0);
	vec3 seed = drop_seed(floor(grid));
	float winding = sin(sheet.y * 47.0 + lane) + 0.37 * sin(sheet.y * 110.0 + lane);
	float x = (fract(grid.x) - 0.24 - 0.52 * seed.x + winding * mix(0.09, 0.035, flow)) * spacing;
	float y = (fract(grid.y) - 0.69 - 0.13 * seed.y) / 5.2;
	float radius = (0.003 + 0.006 * seed.z) * mix(1.0, 0.66, flow);
	float width = max(0.0001, min(radius, spacing * 0.17));
	float length_scale = mix(1.15, 3.2, flow) * (0.76 + 0.53 * slip);
	float load = weight * smoothstep(0.0, 0.22, rain - 0.89 * seed.y + 0.09);
	vec2 head = vec2(x, y / length_scale);
	head.x *= 1.0 + 0.55 * smoothstep(0.0, width, -head.y);
	vec3 drop = lens(head, width, pixel, load);
	float tail = 1.0 - smoothstep(0.0, mix(0.073, 0.132, flow) * (0.55 + 0.45 * seed.z), -y);
	float pearls = pow(0.5 + 0.5 * sin(sheet.y * 395.0 + lane + winding * 2.0), 5.0);
	float film = width * (0.19 + 0.31 * pearls + 0.16 * flow) * tail;
	vec3 wake = lens(vec2(x, -0.37 * pearls * film), max(film, 0.0001), pixel,
		load * tail * (0.60 + 0.40 * pearls) * smoothstep(0.0, width, -y));
	return drop.z > wake.z ? drop : wake;
}

vec3 rainfall(vec3 dir, vec2 screen, float light) {
	vec2 sheet = vec2(atan(dir.x, -dir.z), asin(clamp(dir.y, -1.0, 1.0)));
	float pixel = max(0.0001, length(dFdy(dir)));
	float flow = smoothstep(8.0, 80.0, airspeed);
	vec3 water = beads(sheet, 33.0, pixel, flow);
	vec3 mist = beads(sheet + 0.371, 71.0, pixel, flow);
	if (mist.z > water.z) {
		water = mist;
	}
	if (flow < 1.0) {
		vec3 slide = rivulet(vec2(sheet.x * 18.0, -sheet.y), 1.0 / 18.0, pixel, 0.0, 1.0 - flow);
		slide.y *= -1.0;
		if (slide.z > water.z) {
			water = slide;
		}
	}
	if (flow > 0.0) {
		// Slipstream diverges from a point below the nose and runs aft
		// around the bubble, not vertically across the side windows.
		vec2 radial = vec2(dir.x, dot(dir, vec3(0.0, 0.96, -0.28)));
		float span = length(radial);
		float angle = atan(radial.x, radial.y);
		float arc = atan(span, dot(dir, vec3(0.0, -0.28, -0.96)));
		vec3 stream = rivulet(vec2(angle * 16.0, arc), span / 16.0, pixel,
			1.0, flow * smoothstep(0.08, 0.46, span));
		if (stream.z > water.z) {
			// Project the motion onto the local east/up frame, including on the sides.
			vec2 axis = vec2(0.96 * sin(sheet.x), 0.96 * dir.y * cos(sheet.x) + 0.28 * cos(sheet.y));
			axis /= max(span, 0.001);
			water = vec3(vec2(axis.y, -axis.x) * stream.x + axis * stream.y, stream.z);
		}
	}
	if (water.z <= 0.0) {
		return vec3(0.0);
	}
	vec2 q = water.xy;
	float rim = min(dot(q, q), 1.0);
	vec3 scene = textureLod(outside, screen, 0.0).rgb;
	vec2 bend = q * vec2(-0.008, 0.014) * (0.65 + 0.72 * rim);
	vec3 bent = textureLod(outside, screen + bend, 0.0).rgb;
	// Add only the optical difference: transparent HUD and glass reflections
	// are already in the frame but not in the opaque screen texture.
	float highlight = 1.0 - smoothstep(0.0, 0.28, length(q - vec2(-0.23, 0.51)));
	float crescent = smoothstep(0.23, 0.91, -q.y) * (1.0 - 0.55 * abs(q.x));
	vec3 sky_light = vec3(0.76, 0.89, 1.0) * (0.018 + 0.28 * length(sun) + 0.25 * scene.g);
	sky_light += vec3(1.0, 0.67, 0.38) * pow(light, 8.0);
	float side_glint = smoothstep(0.32, 0.82, -q.x) * (1.0 - smoothstep(0.82, 1.1, rim));
	vec3 reflection = sky_light * (highlight * 1.7 + crescent * 0.78 + side_glint * 0.38 + rim * 0.09);
	// The sky behind a transparent storm cloud can be much brighter than
	// the cloud itself. Limit subtraction so the water never turns ink black.
	vec3 delta = max(bent * (0.96 - 0.21 * rim) - scene, vec3(-0.016));
	return (delta + reflection) * water.z * smoothstep(0.0, 0.25, rain);
}

// Thin rings around a point, of which only short random pieces are scratched.
float scratches(vec2 from, float rings) {
	float r = length(from) * rings;
	float ring = floor(r);
	float turn = (atan(from.y, from.x) + PI) * (3.0 + 4.0 * drop_seed(vec2(ring, 1.7)).x);
	vec3 seed = drop_seed(vec2(ring, floor(turn)) + 0.31);
	float s = fract(turn);
	float pixel = fwidth(r);
	float width = 0.03 + 0.5 * pixel;
	float line = 1.0 - smoothstep(width, width + pixel, abs(fract(r) - 0.5));
	return line * step(0.94, seed.x) * (0.3 + 0.7 * seed.y) * 4.0 * s * (1.0 - s)
		* min(1.0, 0.1 / width);
}

void fragment() {
	vec3 ray = -(INV_VIEW_MATRIX * vec4(VIEW,0.0)).xyz;
	float light = max(dot(ray,sun),0.0);
	float flare = pow(light,20.0) * 0.1 + pow(light,370.0) * 0.33;
	float edge = 1.0 - abs(dot(VIEW, NORMAL));
	vec2 p = normalize(local).xy;
	// A few hairline arcs from polishing catch the light as the sun moves across the bubble.
	float scuffs = (scratches(p - vec2(0.13, -0.41), 134.0) + scratches(p + vec2(0.2, 0.09), 115.0))
		* (1.0 - smoothstep(0.0, 0.55, rain));
	vec3 sky = vec3(0.42,0.68,1.0) * (0.008 + edge*edge*0.49);
	vec3 shine = vec3(1.0,0.72,0.4) * (flare + scuffs*(0.002+0.12*pow(light,8.0)));
	// Fine grit and dried splash rings stick to the bubble, not the camera.
	vec2 cells = p * 42.0;
	float seed = fract(sin(dot(floor(cells), vec2(17.91, 23.88))) * 783.41);
	vec2 center = 0.2 + 0.6 * fract(seed * vec2(11.0, 29.0));
	float radius = length(fract(cells) - center);
	float grit = 1.0 - smoothstep(0.01, 0.073, radius);
	float stain = 1.0 - smoothstep(0.0, 0.035, abs(radius - 0.14));
	float residue = grit * smoothstep(0.67, 1.0, seed) + 0.21 * stain * step(0.95, seed);
	shine += vec3(1.0, 0.89, 0.71) * dust * residue * (0.05 + 0.81 * light * light)
		* (1.0 - 0.9 * rain);
	// Reflect the local eye ray in the curved glass and intersect the
	// dashboard plane. A head shift slides the reflected instruments.
	vec3 radii = vec3(1.46, 1.49, 2.45) * (falcon ? 2.0 : 1.0);
	vec3 bubble = local * radii;
	vec3 bounce = reflect(normalize(bubble-eye),normalize(local/radii));
	float travel_to_dash = ((falcon ? -0.738 : -0.63)-bubble.z)/max(0.001,bounce.z);
	vec2 hit = bubble.xy + bounce.xy * travel_to_dash;
	vec2 uv = vec2(0.5+hit.x/0.86, (-hit.y-0.14)/0.28);
	if (falcon) {
		// Only the two live MFDs share the fleet atlas in a modelled cockpit.
		float side = sign(hit.x);
		vec2 screen = (hit - vec2(side * monitor.x, monitor.y)) / vec2(0.143,-0.143);
		uv = (vec2(512.0 + 430.0 * side, 196.0) + screen * vec2(134.0,108.0)) / vec2(1024.0,268.0);
		uv *= step(max(abs(screen.x), abs(screen.y)), 0.5);
	}
	vec4 dials = texture(instruments, uv);
	float fade = smoothstep(0.0,0.2,uv.y)*(1.0-smoothstep(0.77,1.0,uv.y));
	fade *= step(0.0,travel_to_dash)*step(0.01,bounce.z)*(1.0-smoothstep(0.4,0.43,abs(hit.x)));
	ALBEDO = sky + shine + dials.rgb * (0.08 * dials.a * fade);
	if (rain > 0.0) {
		ALBEDO += rainfall(normalize(local), SCREEN_UV, light);
	}
	ALPHA = 1.0;
}
