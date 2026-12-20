shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, skip_vertex_transform;

uniform sampler2D field : repeat_enable, filter_linear_mipmap;
uniform float elapsed;
uniform float night;
uniform float rain;
uniform vec3 wind;
uniform float density;

varying flat vec3 seed;
varying flat float age;
varying flat float opacity;

void vertex() {
	seed = INSTANCE_CUSTOM.rgb;
	float id = float(INSTANCE_ID);
	vec3 p = vec3(0.0);
	vec2 size;
	vec2 up = normalize((VIEW_MATRIX * vec4(0,1,0,0)).xy + vec2(0.0001));
	if (INSTANCE_CUSTOM.a > 0.5) {
		// Golden-ratio spacing keeps the column filled at every instance budget.
		age = fract(id * 0.618034 + elapsed / 83.0);
		float lift = age * (1.0 - 0.26 * rain);
		float bend = age * age;
		p = wind * (83.0 * bend);
		p.y = 18.0 + lift * (1050.0 - 210.0 * age);
		float spin = seed.x * 6.28 + 9.0 * age;
		vec2 eddy = vec2(cos(spin), sin(spin));
		bool wisp = mod(id, 3.0) == 1.0;
		p.xz += eddy * lift * (wisp ? 180.0 : 78.0);
		float width = (114.0 + 520.0 * lift) * (0.78 + 0.32 * seed.y);
		size = vec2(width * (1.0 + bend * 0.28), width);
		opacity = smoothstep(0.0, 0.052, age) * (1.0 - smoothstep(0.43, 1.0, age));
		opacity *= density * (wisp ? 0.27 : 0.63) * (1.0 - 0.7 * rain);
	} else {
		age = -1.0;
		float flicker = sin(elapsed * 5.6 + id) + 0.6 * sin(elapsed * 12.1 + 8.0 * seed.y);
		float burn = 1.0 - 0.74 * rain;
		float height = (37.0 + 39.0 * seed.z + 7.0 * flicker) * burn;
		p.y = height * 0.24;
		p += wind * (0.4 + 0.4 * seed.x);
		size = vec2(19.0 + 21.0 * seed.x, height);
		opacity = burn;
	}
	vec3 center = (VIEW_MATRIX * MODEL_MATRIX * vec4(p,1.0)).xyz;
	// Thin individual sprites on a close fly-through, before near clipping.
	opacity *= smoothstep(0.0, size.y * 0.34, -center.z);
	VERTEX = center + vec3(mat2(vec2(up.y, -up.x), up) * (VERTEX.xy * size), 0.0);
}

float turbulence(vec2 p) {
	vec2 uv = seed.xy + p * 0.012;
	return dot(vec4(texture(field, uv).r, texture(field, uv * 2.08).g,
		texture(field, uv * 4.37).b, texture(field, uv * 9.13).r),
		vec4(0.48, 0.28, 0.16, 0.08));
}

void fragment() {
	vec2 q = UV * 2.0 - 1.0;
	float radius = length(q);
	float edge = 1.0 - smoothstep(0.74, 1.0, radius);
	if (age >= 0.0) {
		float roll = age * (seed.y - 0.5) * 9.0;
		vec2 rotated = mat2(vec2(cos(roll), sin(roll)), vec2(-sin(roll), cos(roll))) * q;
		float n = turbulence(rotated * 1.74 + vec2(0.0, 3.2 * age));
		float thickness = 0.76 - radius + 1.43 * (n - 0.5);
		float light = (0.51 + n - 0.39 * q.y) * (1.0 - 0.91 * night);
		vec3 soot = mix(vec3(0.056, 0.045, 0.04), vec3(0.33, 0.32, 0.31), age);
		vec3 reflected = vec3(1.0, 0.16, 0.021) * exp(-age * 28.0) * (1.0 - rain);
		ALBEDO = soot * light + reflected;
		ALPHA = edge * smoothstep(-0.15, 0.47, thickness) * min(1.0, opacity);
	} else {
		float n = turbulence(q * vec2(1.6, 0.83) + vec2(seed.z, elapsed * 1.35));
		float heat = 0.66 - abs(q.x) + 0.46 * q.y + 1.8 * (n - 0.5);
		vec3 amber = mix(vec3(1.4, 0.047, 0.002), vec3(5.1, 1.13, 0.03), smoothstep(0.17, 0.76, heat));
		ALBEDO = amber + vec3(3.0, 3.0, 0.68) * smoothstep(0.85, 1.3, heat);
		ALPHA = edge * smoothstep(0.0, 0.43, heat) * opacity;
	}
}
