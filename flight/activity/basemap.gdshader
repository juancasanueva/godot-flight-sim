shader_type canvas_item;
render_mode unshaded;

uniform sampler2D bay : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D peninsula : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D north_height : filter_linear, repeat_disable;
uniform sampler2D south_height : filter_linear, repeat_disable;
uniform vec4 bounds;

void fragment() {
	vec2 uv = bounds.xy + UV * bounds.zw;
	bool south = uv.y > 1.0;
	if (south) {
		uv.y = (uv.y - 1.0) / 0.4;
	}
	vec2 elev = south ? texture(south_height,uv).rg : texture(north_height,uv).rg;
	float metres = dot(elev,vec2(256.0,1.0)) * (255.0/16.0) - 16.0;
	vec3 aerial = south ? texture(peninsula,uv).rgb : texture(bay,uv).rgb;
	// Water imagery contains blank survey tiles and visible acquisition seams.
	// Use the simulator's elevation grid to keep the coastline continuous.
	float depth = smoothstep(-16.0,0.0,metres);
	vec3 water = mix(vec3(0.055,0.17,0.24),vec3(0.10,0.27,0.33),depth);
	vec3 land = aerial * vec3(0.62,0.73,0.80) + vec3(0.02,0.045,0.06);
	float missing = smoothstep(0.85,0.99,min(aerial.r,min(aerial.g,aerial.b)));
	land = mix(land,vec3(0.21,0.30,0.29) + 0.12*smoothstep(0.0,300.0,metres),missing);
	// The wider airport page includes margins beyond the offline mosaic.
	vec2 border = vec2(min(uv.x,1.0-uv.x),south ? 1.0-uv.y : uv.y);
	float covered = smoothstep(-0.002, 0.002, min(border.x,border.y));
	vec3 chart = mix(water,land,smoothstep(0.0,1.5,metres));
	COLOR = vec4(mix(vec3(0.055,0.12,0.18),chart,covered),1.0);
}
