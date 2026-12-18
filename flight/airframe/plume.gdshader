shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, fog_disabled;

// March just the segment inside a tight, throttle-sized box. The entry
// point is the front face, so no screen-sized pass or particles are needed.
uniform vec3 bounds;
uniform float nozzle_scale = 1.0;
uniform bool luminous = true;
uniform float heat;
uniform float flicker = 1.0;
uniform float airflow_time;

varying vec3 entry;
varying vec3 ray;
varying vec3 extent;

void vertex() {
	extent = bounds;
	// Only the gap between the jaws varies on a flat outlet.
	if (bounds.x == bounds.y) {
		extent.x *= nozzle_scale;
	}
	extent.y *= nozzle_scale;
	extent.z *= mix(0.13, 0.89 * flicker, heat);
	entry = VERTEX * extent / bounds;
	VERTEX = entry + vec3(0.0, 0.0, extent.z - bounds.z);
	// Collapse only the light volume, including on escorts sharing this mesh.
	// The separate heat distortion still follows the turbofan outlet.
	if (!luminous) {
		VERTEX = vec3(0.0);
	}
	ray = transpose(mat3(MODELVIEW_MATRIX)) * (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec3 dir = normalize(ray);
	vec3 to_exit = (extent - sign(dir) * entry) / max(abs(dir), vec3(0.00001));
	float step_size = min(to_exit.x, min(to_exit.y, to_exit.z)) / 12.0;
	// Evaluate the same radial profile across each model's box width.
	vec2 radial_scale = vec2(0.68) / extent.xy;
	vec3 light = vec3(0.0);
	for (int i = 0; i < 12; i++) {
		vec3 p = entry + dir * (float(i) + 0.5) * step_size;
		p.xy *= radial_scale;
		float t = 0.5 + 0.5 * p.z / extent.z;
		float flow = 22.0 * t - airflow_time * 39.0;
		vec2 eddy = sin(p.yx * 12.0 + vec2(flow, flow * 1.4));
		float r = length(p.xy + eddy * (0.008 + t * 0.061));
		float wave = cos(t * 27.0 + r * 9.0 + 0.8 * sin(flow));
		float radius = 0.48 - 0.24 * t + 0.05 * wave * heat;
		float d = r / radius;
		float core = exp(-4.3 * d * d);
		float mantle = exp(-13.0 * (d - 0.74) * (d - 0.74));
		float density = (1.0 - smoothstep(0.07, 1.0, t)) * (1.0 - smoothstep(0.50, 0.67, r));
		float tongues = pow(0.5 + 0.5 * sin(flow + dot(p.xy, vec2(23.0, 39.0))), 3.0);
		vec3 fringe = mix(vec3(0.32, 0.27, 0.72), vec3(1.7, 0.41, 0.09), t * heat);
		light += density * (vec3(3.1, 1.42, 0.53) * core * (1.0 + heat * 0.56 * wave)
			+ fringe * mantle * (1.0 - t + heat * tongues));
	}
	ALBEDO = light * step_size * (0.68 + heat);
	ALPHA = 1.0;
}
