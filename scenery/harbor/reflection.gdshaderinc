// Planar proxies keep reflections visible off screen without a second camera.
uniform sampler2D skyline : filter_linear, repeat_disable;
uniform bool river_fleet = false;
uniform vec4 vessels[10]; // (center.xz, stern direction.xz), in fleet order
uniform int quality = 1;
uniform vec3 aircraft_origin;
uniform vec3 aircraft_right;
uniform vec3 aircraft_aft;
uniform vec3 aircraft_tip; // Local starboard tip; zero disables the proxy.

float aircraft_reflection(vec3 p, vec3 ray) {
	vec3 offset = p - aircraft_origin;
	float depth = -dot(offset, ray);
	float reach = quality == 2 ? 180.0 : 100.0;
	if (depth <= 0.0 || depth >= reach) { return 0.0; }
	// Most rays miss even the bounding sphere. Only transform close
	// passes into aircraft space, relative to their nearest point.
	vec3 closest = offset + ray * depth;
	if (dot(closest, closest) > 196.0) { return 0.0; }
	vec3 up = cross(aircraft_aft, aircraft_right);
	mat3 local = transpose(mat3(aircraft_right, up, aircraft_aft));
	vec3 origin = local * closest;
	vec3 direction = local * ray;

	// An ellipsoid keeps the fuselage visible edge-on. Intersect the
	// tapered wings and tailplane separately at the animated wing height.
	vec3 radii = vec3(1.05, 0.93, 8.5);
	vec3 body = origin / radii;
	vec3 axis = normalize(direction / radii);
	vec3 miss = body - dot(body, axis) * axis;
	float mask = 1.0 - smoothstep(0.65, 1.35, dot(miss, miss));
	if (abs(direction.y) > 0.001) {
		float t = (aircraft_tip.y - origin.y) / direction.y;
		vec2 hit = (origin + t * direction).xz;
		float x = abs(hit.x);
		float span_fraction = clamp(x / aircraft_tip.x, 0.0, 1.0);
		float chord = mix(2.95, 0.55, span_fraction);
		float center = mix(0.6, aircraft_tip.z, span_fraction);
		float wing = max(x - aircraft_tip.x, abs(hit.y - center) - chord);
		float tail = max(x - 3.2, abs(hit.y - 5.7 - 0.32 * x) - 1.1);
		if (depth + t > 0.0) {
			mask = max(mask, 1.0 - smoothstep(-0.2, 0.2, min(wing, tail)));
		}
	}
	return mask * (1.0 - smoothstep(reach * 0.48, reach, depth));
}

float bay_bridge(vec3 p, vec3 ray, vec2 origin, vec2 axis, float span_length, bool west) {
	vec2 n = vec2(-axis.y,axis.x);
	float speed = dot(ray.xz,n);
	if (abs(speed) < 0.001) { return 0.0; }
	float t = dot(origin-p.xz,n)/speed;
	if (t < 0.0 || t > 3800.0) { return 0.0; }
	float x = dot(p.xz + ray.xz*t-origin,axis);
	if (x < 0.0 || x > span_length) { return 0.0; }
	float y = p.y + ray.y*t;
	float tower = abs(x - 251.0);
	float deck = abs(y-63.0) - 4.0;
	if (west) {
		float local = abs(x-1700.0);
		tower = min(abs(local-400.0),abs(local-1120.0));
		deck = abs(y-66.5) - 7.5;
		if (local > 400.0 && local < 1120.0) {
			float cable = 86.0 + 94.0*pow(abs(local-760.0)/360.0,2.0);
			deck = min(deck,abs(y-cable)-1.9);
		}
	}
	float steel = min(deck,max(tower-9.0,y-185.0));
	return 1.0-smoothstep(0.0,2.0,steel);
}

vec3 city(vec3 sky, vec3 p, vec3 ray, float darkness) {
	vec2 axis = vec2(0.6,0.8);
	vec2 normal = vec2(-0.8,0.6);
	vec2 d = vec2(6820.0,3150.0)-p.xz;
	float speed = dot(ray.xz,normal);
	if (speed <= 0.025) { return sky; }
	float t = dot(d,normal)/speed;
	if (t < 0.0 || t > 5100.0) { return sky; }
	float along = dot(ray.xz*t-d,axis);
	float height = p.y + t*ray.y;
	vec2 tower = textureLod(skyline,vec2(0.5+along/6144.0,0.5),0.0).rg;
	float roof = tower.x*420.0;
	float solid = smoothstep(0.0,6.0,roof-height)*step(1.0,roof);
	float windows = smoothstep(0.58,0.81,fract(height*0.28+tower.g));
	vec3 tint = mix(vec3(0.14,0.19,0.24),vec3(0.37,0.28,0.21),tower.g);
	tint = mix(tint, vec3(0.013,0.03,0.055)+windows*vec3(0.61,0.34,0.11),darkness);
	// The skyline is one card through downtown: let it go before its end shows.
	return mix(sky,tint,solid*smoothstep(250.0,1000.0,t)*(1.0-smoothstep(3200.0,5100.0,t)));
}

vec4 shipping(vec3 p, vec3 ray, float darkness) {
	if (regional_map.x == 0.0 && (p.x < -2600.0 || p.x > 9800.0 || abs(p.z) > 3700.0)) { return vec4(0.0); }
	int count = quality == 0 ? 2 : 10;
	for (int i=0; i<count; i++) {
		vec4 ship = vessels[i];
		vec2 d = ship.xy-p.xz;
		float limit = i < 2 ? 1100.0 : 510.0;
		if (dot(d,d) > limit*limit) { continue; }
		vec2 side = vec2(ship.w,-ship.z);
		vec2 local = vec2(dot(d,side),dot(d,ship.zw));
		vec2 velocity = vec2(dot(ray.xz,side),dot(ray.xz,ship.zw));
		vec2 inv = mix(vec2(-1.0),vec2(1.0),step(vec2(0.0),velocity))/max(abs(velocity),vec2(0.0001));
		vec2 hull = i<2 ? vec2(17.5,110.0) : (i<6 ? vec2(7.5,26.0) : vec2(2.4,10.0));
		if (river_fleet) { hull = vec2(3.7,19.0); }
		vec2 near = local*inv - hull*abs(inv);
		vec2 far = local*inv + hull*abs(inv);
		float t = max(0.0,max(near.x,near.y));
		float exit_t = min(far.x,far.y);
		if (t >= exit_t) { continue; }
		// Clip the two diagonal bow planes too. A rectangular proxy would
		// project a dark corner beyond the tip of a pointed bow.
		float taper = i < 2 ? 0.30 : 0.42;
		float slope = hull.x/(hull.y*taper);
		vec2 planes = vec2(-1.0,1.0);
		vec2 gradients = velocity.y*slope + planes*velocity.x;
		vec2 gap = (local.y-hull.y)*slope + planes*local.x;
		for (int edge=0; edge<2; edge++) {
			float speed = gradients[edge];
			if (speed > 0.0) {
				t = max(t,gap[edge]/max(speed,0.0001));
			} else {
				exit_t = min(exit_t,gap[edge]/min(speed,-0.0001));
			}
		}
		if (t >= exit_t) { continue; }
		float y = p.y+ray.y*t;
		float z = velocity.y*t-local.y;
		float height = i<2 ? (abs(z-65.0)<15.0 ? 35.0 : 21.0) : (i<6 ? 11.0 : 25.0-2.2*abs(z));
		if (river_fleet) { height = 4.7; }
		if (y < 0.0 || y > height) { continue; }
		vec3 paint = vec3(0.59,0.62,0.63);
		if (!river_fleet && i<2 && y<23.0) {
			paint = y<12.0 ? vec3(0.071,0.12,0.17) : vec3(0.38,0.062,0.025);
		}
		float lamp = step(0.66,fract(y*0.3))*step(0.48,paint.b);
		paint = mix(paint,paint*0.07 + lamp*vec3(0.93,0.51,0.19),darkness);
		return vec4(paint, 1.0-smoothstep(limit*0.7,limit,t));
	}
	return vec4(0.0);
}
