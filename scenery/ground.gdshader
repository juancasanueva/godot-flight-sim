shader_type spatial;

uniform sampler2D relief : filter_linear, repeat_disable;
uniform sampler2D bay : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D city : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec2 gate_uv;
uniform float span;

varying vec2 inset_uv;
varying float altitude;

float elevation(vec2 uv) {
	vec2 rg = textureLod(relief, uv, 0.0).rg;
	return dot(rg, vec2(256.0, 1.0)) * (255.0 / 16.0) - 16.0;
}

void vertex() {
	vec2 position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
	UV = position / span + gate_uv;
	// The detailed orthophoto starts 7 tiles east and 16 south at zoom 15.
	inset_uv = (UV * 40.0 - vec2(7.0, 16.0)) / 16.0;
	altitude = elevation(UV);
	VERTEX.y = altitude;
	vec2 d = vec2(1.0 / 1280.0, 0.0);
	NORMAL = normalize(vec3(
		elevation(UV - d.xy) - elevation(UV + d.xy),
		2.0 * span / 1280.0,
		elevation(UV - d.yx) - elevation(UV + d.yx)));
}

void fragment() {
	vec2 edge = min(inset_uv, 1.0 - inset_uv);
	float blend = smoothstep(0.0, 0.018, min(edge.x, edge.y));
	vec3 aerial = mix(texture(bay, UV).rgb, texture(city, inset_uv).rgb, blend);
	// Lift the sand strip where the DEM and the photographed tide differ.
	vec3 shore = mix(vec3(0.19, 0.154, 0.106), aerial, smoothstep(0.0, 2.4, altitude));
	ALBEDO = shore * vec3(1.02, 1.02, 0.97);
	ROUGHNESS = 0.94;
}
