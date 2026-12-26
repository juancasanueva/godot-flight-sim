// A gyro horizon drawn as a real ball: each pixel is traced onto the sphere, so the
// markings stay sharp at any zoom and curve toward the rim.
uniform mat3 attitude; // Aircraft axes with the heading removed.
uniform float heading = 0.0; // Radians, clockwise.
uniform vec3 sky : source_color = vec3(0.16, 0.42, 0.72);
uniform vec3 earth : source_color = vec3(0.36, 0.19, 0.10);
uniform vec3 mark : source_color = vec3(0.95, 0.95, 0.90);
uniform vec4 mark_above : source_color = vec4(0.0); // Its opacity replaces that colour over the sky.
uniform vec3 wings : source_color = vec3(1.0, 0.70, 0.12);
uniform sampler2D digits : source_color, filter_linear, repeat_disable; // 10 to 80, side by side.
uniform float flag = 0.0; // The OFF flag, for a ball without power.
uniform bool standby = false;
uniform bool globe = false; // A net of parallels and meridians, with the courses under the horizon,
uniform sampler2D courses : source_color, filter_linear, repeat_disable; // N, 3, 6 to 33, side by side.

float stroke(float distance_to, float width, float blur) {
	return 1.0 - smoothstep(width - blur, width + blur, abs(distance_to));
}

float bar(vec2 p, vec2 a, vec2 b, float width, float blur) {
	vec2 way = b - a;
	float t = clamp(dot(p - a, way) / dot(way, way), 0.0, 1.0);
	return stroke(length(p - a - way * t), width, blur);
}

// `p` runs from -1 to 1 over the instrument.
vec3 ball(vec2 p) {
	float r = length(p);
	float blur = fwidth(r) + 0.002;
	float window = 0.90;
	float reach = min(r / window, 0.9999);
	// The magnified front of the ball: 55 degrees from the centre to the rim.
	float angle = asin(reach) * 0.61;
	vec3 look = vec3(p / max(r, 0.0001) * sin(angle), -cos(angle));
	vec3 world = attitude * look;
	float latitude = degrees(asin(clamp(world.y, -1.0, 1.0)));
	float longitude = degrees(atan(world.x, -world.z));
	float fine = degrees(fwidth(angle)) + 0.05;
	vec3 paint = mix(earth, sky, smoothstep(-fine, fine, latitude));
	paint *= latitude > 0.0 ? 1.0 - 0.45 * smoothstep(0.0, 70.0, latitude) : 0.78 + 0.35 * smoothstep(-60.0, 0.0, latitude);

	// Pitch ladder: a long line with its number every ten degrees, short ones between.
	float across = abs(longitude) * cos(radians(latitude));
	float step_five = round(latitude / 5.0) * 5.0;
	bool ten = abs(mod(step_five + 0.5, 10.0) - 0.5) < 0.1;
	float room = ten ? 13.0 : 6.0;
	float ladder = stroke(latitude - step_five, 0.32, fine) * (1.0 - smoothstep(room - fine, room + fine, across));
	if (step_five == 0.0 || abs(step_five) > 85.0) {
		ladder = 0.0;
	}
	if (ten && step_five != 0.0 && abs(step_five) < 85.0) {
		vec2 cell = vec2((abs(longitude) * cos(radians(latitude)) - 18.0) * sign(longitude) / 9.0, (latitude - step_five) / 7.0);
		if (abs(cell.x) < 0.5 && abs(cell.y) < 0.5) {
			float index = abs(step_five) / 10.0 - 1.0;
			ladder = max(ladder, textureLod(digits, vec2((index + cell.x + 0.5) / 8.0, 0.5 - cell.y), 0.0).a);
		}
	}
	// Horizon with a tick every ten degrees of heading.
	float turn = degrees(heading) + longitude;
	float tick = stroke(mod(turn + 5.0, 10.0) - 5.0, 0.35, fine) * step(latitude, 0.0) * smoothstep(-2.6 - fine, -2.6, latitude);
	ladder = max(ladder, max(stroke(latitude, 0.45, fine), tick));
	if (globe) {
		float narrow = cos(radians(latitude));
		float parallel = stroke(latitude - round(latitude / 10.0) * 10.0, abs(latitude) < 5.0 ? 0.6 : 0.24, fine) * step(abs(latitude), 85.0);
		float course = round(turn / 10.0) * 10.0;
		float meridian = stroke((turn - course) * narrow, abs(mod(course + 0.5, 30.0) - 0.5) < 0.1 ? 0.36 : 0.2, fine) * step(abs(latitude), 80.0);
		ladder = max(parallel, meridian * 0.9) * 0.85;
		// Numbers of the climb beside the nose, and the courses below the horizon.
		vec2 cell = vec2((longitude * narrow - 5.0) / 9.0, (latitude - step_five) / 7.5);
		if (ten && step_five != 0.0 && abs(step_five) < 85.0 && abs(cell.x) < 0.5 && abs(cell.y) < 0.5) {
			ladder = mix(ladder * 0.3, 1.0, textureLod(digits, vec2((abs(step_five) / 10.0 - 0.5 + cell.x) / 8.0, 0.5 - cell.y), 0.0).a);
		}
		float third = round(turn / 30.0);
		vec2 name = vec2((turn - third * 30.0) * narrow / 9.0, (latitude + 5.0) / 7.5);
		if (abs(name.x) < 0.5 && abs(name.y) < 0.5) {
			ladder = mix(ladder * 0.3, 1.0, textureLod(courses, vec2((mod(third, 12.0) + 0.5 + name.x) / 12.0, 0.5 - name.y), 0.0).a);
		}
	}
	paint = mix(paint, mix(mark, mark_above.rgb, mark_above.a * smoothstep(-fine, fine, latitude)), ladder);

	// Light from above, and the shadow of the case around the ball.
	vec3 normal = vec3(p / window, sqrt(max(0.0, 1.0 - reach * reach)));
	float light = 0.50 + 0.62 * max(0.0, dot(normal, normalize(vec3(-0.25, 0.55, 0.8))));
	paint *= light * (1.0 - 0.72 * smoothstep(0.72, 1.0, reach));

	// The fixed ring with the bank scale, and the pointer that hangs from the sky.
	vec3 ring = vec3(0.020, 0.024, 0.028);
	float around = degrees(atan(p.x, p.y));
	float scale = 0.0;
	for (int i = 0; i < 13; i++) {
		float at = float[](-90.0, -60.0, -45.0, -30.0, -20.0, -10.0, 0.0, 10.0, 20.0, 30.0, 45.0, 60.0, 90.0)[i];
		bool major = abs(at) == 30.0 || abs(at) == 60.0 || abs(at) == 90.0 || at == 0.0;
		vec2 way = vec2(sin(radians(at)), cos(radians(at)));
		scale = max(scale, bar(p, way * (major ? 0.90 : 0.935), way * 0.985, major ? 0.012 : 0.008, blur));
	}
	ring = mix(ring, mark, scale);
	vec3 color = mix(paint, ring, smoothstep(window - blur, window + blur, r));
	vec2 up = normalize(vec2(attitude[0].y, attitude[1].y) + vec2(0.0, 0.00001));
	vec2 local = vec2(dot(p, vec2(up.y, -up.x)), dot(p, up));
	float pointer = 1.0 - smoothstep(-blur, blur, max(abs(local.x) - (0.885 - local.y) * 0.62, 0.74 - local.y));
	color = mix(color, wings, pointer);

	// Fixed wings: a W for the main ball, a bar for the standby one.
	float sign_ = 0.0;
	vec2 q = vec2(abs(p.x), p.y);
	if (standby) {
		sign_ = max(bar(q, vec2(0.20, 0.0), vec2(0.52, 0.0), 0.026, blur), bar(q, vec2(0.20, 0.0), vec2(0.20, -0.08), 0.022, blur));
		sign_ = max(sign_, 1.0 - smoothstep(0.035, 0.035 + blur, r));
	} else {
		sign_ = max(bar(q, vec2(0.0, 0.0), vec2(0.13, -0.13), 0.022, blur), bar(q, vec2(0.13, -0.13), vec2(0.26, 0.0), 0.022, blur));
		sign_ = max(sign_, bar(q, vec2(0.26, 0.0), vec2(0.62, 0.0), 0.022, blur));
	}
	float shade = max(0.0, sign_ - 0.0);
	color = mix(color, wings, shade);

	if (flag > 0.5) {
		float plate = step(abs(p.x + 0.45), 0.24) * step(abs(p.y - 0.42), 0.13);
		float letters = max(max(stroke(length((p - vec2(-0.59, 0.42)) * vec2(1.0, 0.8)) - 0.05, 0.012, blur),
				max(bar(p, vec2(-0.47, 0.35), vec2(-0.47, 0.49), 0.012, blur), bar(p, vec2(-0.47, 0.485), vec2(-0.39, 0.485), 0.012, blur))),
				max(bar(p, vec2(-0.33, 0.35), vec2(-0.33, 0.49), 0.012, blur), bar(p, vec2(-0.33, 0.485), vec2(-0.25, 0.485), 0.012, blur)));
		letters = max(letters, max(bar(p, vec2(-0.47, 0.425), vec2(-0.41, 0.425), 0.012, blur), bar(p, vec2(-0.33, 0.425), vec2(-0.27, 0.425), 0.012, blur)));
		color = mix(color, mix(vec3(0.75, 0.06, 0.03), vec3(0.95), letters), plate);
	}
	return color;
}
