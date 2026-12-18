shader_type spatial;
render_mode cull_front, unshaded, fog_disabled, depth_draw_never, blend_add;

uniform sampler2D instruments : source_color, filter_linear, repeat_disable;
uniform bool falcon = false;
uniform vec3 sun;
uniform vec3 eye;
uniform sampler2D outside : hint_screen_texture, filter_linear, repeat_disable;
uniform float travel;
uniform float rain;
uniform float dust;

varying vec3 local;
void vertex() {
	local = VERTEX;
	// Keep the glass outside the deeper F-16C tub so the pedals and
	// consoles occlude its reflections, grit and rain.
	if (falcon) {
		VERTEX *= 2.0;
	}
}

// Bin drops on the bubble rather than the viewport, so a head turn reveals
// new glass. Each column has a different slip rate and a wandering wake.
vec3 bead(vec2 sheet, float scale, vec2 screen, float light) {
	vec2 grid = sheet*scale;
	float column = floor(grid.x);
	float seed = fract(sin(column*41.7)*1472.61);
	grid.y -= travel*(0.66+seed)*scale*0.17 + seed*11.0;
	float r = fract(sin(dot(floor(grid),vec2(13.71,7.63)))*3245.6);
	vec2 p = fract(grid)-0.5;
	p.x += (r-0.5)*0.52 + 0.073*sin(grid.y*4.0+seed*9.0);
	p.y += 0.12;
	float trail = (1.0-smoothstep(0.0,0.023,abs(p.x)))*smoothstep(0.0,0.35,-p.y);
	p *= vec2(1.0,0.75)/(0.042+0.12*r*r);
	float edge = dot(p,p);
	float mask = (1.0-smoothstep(0.65,1.12,edge))*smoothstep(0.32,0.78,r);
	vec3 glint = vec3(0.74,0.87,1.0) + vec3(1.4,0.64,0.17)*light;
	vec3 result = glint*trail*0.19*r;
	if (mask > 0.0) {
		vec3 background = textureLod(outside,screen,0.0).rgb;
		vec3 bent = textureLod(outside,screen+p*vec2(0.012,-0.018),0.0).rgb;
		float spec = 1.0-smoothstep(0.0,0.32,length(p-vec2(-0.25,0.58)));
		result += mask*((bent-background*1.22) + glint*(spec*1.48 + 0.28*edge*edge));
	}
	return result;
}

void fragment() {
	vec3 ray = -(INV_VIEW_MATRIX * vec4(VIEW,0.0)).xyz;
	float light = max(dot(ray,sun),0.0);
	float flare = pow(light,20.0) * 0.1 + pow(light,370.0) * 0.33;
	float edge = 1.0 - abs(dot(VIEW, NORMAL));
	vec2 p = normalize(local).xy;
	// Scattered arcs catch the light as the sun moves across the bubble.
	vec2 scratch = vec2(length(p-vec2(0.13,-0.41)),length(p+vec2(0.2,0.09)));
	vec2 grooves = sin(scratch*vec2(840.0,720.0) + 2.4*sin(scratch*107.0));
	float scuffs = pow(max(0.0,grooves.x*grooves.y),4.0);
	vec3 sky = vec3(0.42,0.68,1.0) * (0.008 + edge*edge*0.49);
	vec3 shine = vec3(1.0,0.72,0.4) * (flare + scuffs*(0.01+0.19*pow(light,4.0)));
	// Fine grit and dried splash rings stick to the bubble, not the camera.
	vec2 cells = p * 42.0;
	float seed = fract(sin(dot(floor(cells), vec2(17.91, 23.88))) * 783.41);
	vec2 center = 0.2 + 0.6 * fract(seed * vec2(11.0, 29.0));
	float radius = length(fract(cells) - center);
	float grit = 1.0 - smoothstep(0.01, 0.073, radius);
	float stain = 1.0 - smoothstep(0.0, 0.035, abs(radius - 0.14));
	float residue = grit * smoothstep(0.67, 1.0, seed) + 0.21 * stain * step(0.95, seed);
	shine += vec3(1.0, 0.89, 0.71) * dust * residue * (0.15 + 0.81 * light * light)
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
		// Only the two live MFDs share the fleet atlas in the F-16C.
		float side = sign(hit.x);
		vec2 screen = (hit - vec2(side * 0.235, -0.396)) / vec2(0.143,-0.143);
		uv = (vec2(512.0 + 430.0 * side, 196.0) + screen * vec2(134.0,108.0)) / vec2(1024.0,268.0);
		uv *= step(max(abs(screen.x), abs(screen.y)), 0.5);
	}
	vec4 dials = texture(instruments, uv);
	float fade = smoothstep(0.0,0.2,uv.y)*(1.0-smoothstep(0.77,1.0,uv.y));
	fade *= step(0.0,travel_to_dash)*step(0.01,bounce.z)*(1.0-smoothstep(0.4,0.43,abs(hit.x)));
	ALBEDO = sky + shine + dials.rgb * (0.08 * dials.a * fade);
	if (rain > 0.0) {
		vec2 sheet = vec2(atan(local.x,-local.z),asin(p.y));
		ALBEDO += min(1.0,rain*1.65)*(bead(sheet,14.0,SCREEN_UV,light)
			+ 0.69*bead(sheet+0.26,32.0,SCREEN_UV,light));
	}
	ALPHA = 1.0;
}
