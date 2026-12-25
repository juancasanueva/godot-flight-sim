shader_type canvas_item;
render_mode unshaded;
// The ground of the Gripen's displays, from the same survey as basemap.gdshader. As a map it shows
// green land with ochre towns and dark blue water; for the radar, grey land with a bright shore.
uniform sampler2D bay : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D peninsula : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D north_height : filter_linear, repeat_disable;
uniform sampler2D south_height : filter_linear, repeat_disable;
uniform vec4 bounds;
uniform float radar = 0.0;

float height_at(vec2 uv, bool south) {
	vec2 pair = south ? texture(south_height, uv).rg : texture(north_height, uv).rg;
	return dot(pair, vec2(256.0, 1.0)) * (255.0 / 16.0) - 16.0;
}

void fragment() {
	vec2 uv = bounds.xy + UV * bounds.zw;
	bool south = uv.y > 1.0;
	if (south) {
		uv.y = (uv.y - 1.0) / 0.4;
	}
	float metres = height_at(uv, south);
	vec3 photo = south ? texture(peninsula, uv).rgb : texture(bay, uv).rgb;
	float shore = smoothstep(0.0, 1.5, metres);
	float light = dot(photo, vec3(0.3, 0.5, 0.2));
	// Streets and roofs are grey in the photograph, fields and woods are not.
	float grey = 1.0 - smoothstep(0.02, 0.075, max(photo.r, max(photo.g, photo.b)) - min(photo.r, min(photo.g, photo.b)));
	float town = grey * smoothstep(0.06, 0.24, light) * (1.0 - smoothstep(0.85, 0.98, light));
	float slope = clamp(height_at(uv + vec2(0.0016, 0.0016), south) - metres, -90.0, 90.0) / 90.0;
	vec3 land = mix(vec3(0.38, 0.46, 0.17), vec3(0.47, 0.44, 0.22), smoothstep(120.0, 900.0, metres));
	land = mix(land, vec3(0.62, 0.46, 0.24), town * 0.6) * (1.0 - 0.4 * slope);
	vec3 chart = mix(vec3(0.05, 0.075, 0.33), land, shore);
	float edge = 1.0 - smoothstep(0.0, 1.0, abs(metres - 0.75) / max(fwidth(metres) * 1.6, 0.05));
	float echo = 0.15 + 0.06 * shore + shore * (0.1 * light - 0.09 * slope);
	vec3 scan = vec3(echo) + vec3(0.42) * edge * smoothstep(0.0, 0.2, fwidth(metres));
	vec2 border = vec2(min(uv.x, 1.0 - uv.x), south ? 1.0 - uv.y : uv.y);
	float covered = smoothstep(-0.002, 0.002, min(border.x, border.y));
	vec3 beyond = mix(vec3(0.05, 0.075, 0.33), vec3(0.15), radar);
	COLOR = vec4(mix(beyond, mix(chart, scan, radar), covered), 1.0);
}
