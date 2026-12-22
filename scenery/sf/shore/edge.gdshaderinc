// The mapped edge of the port and the lakes, shared by both terrain shaders.
uniform sampler2D banks : filter_linear, repeat_disable, hint_default_black;
uniform sampler2D shelter : filter_linear, repeat_disable, hint_default_black;

float sheltered(vec2 map, float side) {
	return smoothstep(0.35, 0.65, texture(shelter, map / vec2(side, 1.4 * side)).r);
}

// Metres out from the shore, negative on land, for the sea and for lakes.
// The survey's alpha tells which water is the nearest and its blue holds the
// graded airfields, whose fill the shoreline does not always show.
vec2 edge_field(vec2 map, float side, vec4 survey) {
	float reach = (texture(banks, map / vec2(side, 1.4 * side)).r * 255.0 - 128.0) * (40.0 / 127.0);
	if (survey.b > 0.5) { return vec2(-40.0); }
	return survey.a > 0.5 ? vec2(reach, -40.0) : vec2(-40.0, reach);
}

// Quays, piers and fill where the photograph is a little out of place and
// shows water, or the shadow of a shed that stands elsewhere.
vec3 quay(vec3 land, vec3 aerial, sampler2D noise, vec2 p, float coast, float inside) {
	float behind = smoothstep(-39.0, -26.0, coast) * inside;
	float luma = dot(aerial, vec3(0.3, 0.59, 0.11));
	float murk = max(smoothstep(-0.012, 0.010, aerial.b - aerial.r), 1.0 - smoothstep(0.05, 0.13, luma));
	vec3 broad = texture(noise, p / 61.0).rgb - 0.5;
	vec3 fine = texture(noise, p.yx / 7.0).rgb - 0.5;
	vec3 paving = mix(vec3(0.190, 0.186, 0.176), vec3(0.315, 0.306, 0.285), 0.5 + broad.b);
	vec2 slab = abs(fract(p / 6.0) - 0.5);
	paving *= 1.0 + 0.5 * fine.b - 0.22 * smoothstep(0.47, 0.5, max(slab.x, slab.y)) * (1.0 - smoothstep(0.1, 0.8, length(fwidth(p))));
	// Bright bare ground beside the water is concrete, not sand.
	float green = smoothstep(0.004, 0.030, aerial.g - max(aerial.r, aerial.b));
	float bare = smoothstep(0.13, 0.24, luma) * (1.0 - green);
	return mix(land, paving, behind * mix(mix(0.30, 0.80, bare), 0.88, murk));
}

// Lakes, lagoons and salt ponds lie in the terrain itself.
void still_water(vec2 p, float amount, sampler2D noise, float dark, mat4 to_view, vec3 view, float away,
		inout vec3 albedo, inout vec3 normal, inout vec3 emission, inout float roughness) {
	if (amount <= 0.0) { return; }
	vec2 drift = vec2(TIME * 0.0042, TIME * 0.0027);
	vec2 wave = texture(noise, p / 41.0 + drift).rb + texture(noise, p.yx / 17.0 - drift * 1.9).rb - 1.0;
	float calm = 1.0 - smoothstep(300.0, 2600.0, away);
	vec3 up = normalize(mat3(to_view) * vec3(wave.x * 0.10 * calm, 1.0, wave.y * 0.10 * calm));
	normal = normalize(mix(normal, up, amount));
	vec3 water = mix(vec3(0.014, 0.034, 0.030), vec3(0.036, 0.062, 0.046), texture(noise, p / 330.0).b);
	albedo = mix(albedo, water, amount);
	float fresnel = 0.03 + 0.97 * pow(1.0 - clamp(dot(up, view), 0.0, 1.0), 5.0);
	emission = mix(emission, mix(vec3(0.19, 0.27, 0.36), vec3(0.006, 0.009, 0.018), dark) * fresnel * 0.55, amount);
	roughness = mix(roughness, 0.09, amount);
}
