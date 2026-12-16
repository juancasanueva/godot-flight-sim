shader_type spatial;

varying vec2 facade;
varying float roof;
varying float height;
varying float shade;

void vertex() {
	vec3 size = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz),
		length(MODEL_MATRIX[2].xyz));
	roof = abs(NORMAL.y);
	height = size.y;
	facade = vec2(UV.x * mix(size.x, size.z, abs(NORMAL.x)), UV.y * size.y);
	shade = smoothstep(0.0, 0.9, VERTEX.y + 0.5);
}

void fragment() {
	float office = smoothstep(33.0, 72.0, height);
	vec2 cells = facade / vec2(3.0, 3.6);
	vec2 frame = abs(fract(cells) - 0.5);
	float panes = 1.0 - smoothstep(0.27, 0.34, max(frame.x, frame.y) - office * 0.13);
	float detail = 1.0 - smoothstep(0.35, 1.15, length(fwidth(cells)));
	float windows = mix(0.37 + office * 0.32, panes, detail);
	vec3 glass = mix(vec3(0.052, 0.073, 0.095), vec3(0.061, 0.133, 0.185), office);
	vec3 wall = mix(COLOR.rgb, glass, windows) * (0.53 + 0.47 * shade);
	float parapet = step(0.46, max(abs(UV.x - 0.5), abs(UV.y - 0.5)));
	ALBEDO = mix(wall, COLOR.rgb * (0.74 + 0.21 * parapet), roof);
	ROUGHNESS = mix(0.84, 0.29, windows * (1.0 - roof));
	METALLIC = office * windows * 0.28;
}
