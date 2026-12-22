shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
// A smoke trail laid along local X. Vertices carry metres along the track in
// UV.x and the side of the ribbon in UV.y; the shader turns it to the camera.

uniform vec3 tint : source_color = vec3(1.0);
uniform float head = -1.0;
uniform float speed = 150.0;
uniform float light = 1.0;
uniform sampler2D field : repeat_enable, filter_linear_mipmap;
const float LIFE = 46.0;
varying float age;
varying float along;

void vertex() {
	along = UV.x;
	age = (head - along) / speed;
	float width = 1.2 + 2.1 * sqrt(clamp(age, 0.0, LIFE));
	vec3 p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 track = normalize(MODEL_MATRIX[0].xyz);
	vec3 side = normalize(cross(track, CAMERA_POSITION_WORLD - p));
	p += side * (UV.y - 0.5) * width * 2.0;
	// The trail settles and drifts with the wind.
	p += vec3(0.9, -0.30, 0.6) * clamp(age, 0.0, LIFE);
	VERTEX = (VIEW_MATRIX * vec4(p, 1.0)).xyz;
	POSITION = PROJECTION_MATRIX * vec4(VERTEX, 1.0);
}

void fragment() {
	if (age < 0.0 || age > LIFE) {
		discard;
	}
	float across = abs(UV.y - 0.5) * 2.0;
	float puff = texture(field, vec2(along / 260.0, UV.y * 0.33 + along / 900.0)).b;
	float body = 1.0 - smoothstep(0.30 + 0.50 * puff, 1.0, across);
	float fade = smoothstep(0.0, 0.12, age) * pow(1.0 - age / LIFE, 1.4);
	ALBEDO = tint * light * (0.78 + 0.36 * puff);
	ALPHA = body * fade * 0.94;
}
