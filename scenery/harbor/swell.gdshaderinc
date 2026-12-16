// Flood current narrows and accelerates at the Gate, bending into the bay.
vec2 tidal_flow(vec2 p) {
	float strait = 1.0-smoothstep(500.0,4100.0,abs(p.x)+abs(p.y)*2.1);
	float turn = smoothstep(300.0,8000.0,p.x);
	return vec2(0.42+1.65*strait, -0.36+1.2*turn);
}

uniform float sea_time;
uniform float storm;
uniform vec4 pacific = vec4(0.072, 0.019, 0.0, 0.43);
uniform vec4 crossing = vec4(0.037, -0.096, 0.0, 0.18);

// Return (east slope, height, south slope). A second harmonic narrows
// the crests. Its derivative tilts the specular reflection and the hulls.
vec3 swell(vec2 p) {
	vec2 phase = vec2(dot(p, pacific.xy) - pacific.z, dot(p, crossing.xy) - crossing.z);
	vec2 wave = vec2(pacific.w, crossing.w);
	vec2 h = sin(phase);
	vec2 d = wave * cos(phase) * (1.0 + 0.4 * h);
	vec2 slope = d.x * pacific.xy + d.y * crossing.xy;
	return vec3(slope.x, dot(h + 0.2 * (h*h - 0.5), wave), slope.y);
}

float surface_height(vec2 p, vec3 camera) {
	return swell(p).y * (1.0 - smoothstep(350.0, 1250.0, length(p-camera.xz)));
}
