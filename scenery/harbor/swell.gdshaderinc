// Flood current narrows and accelerates at the Gate, bending into the bay.
vec2 tidal_flow(vec2 p) {
	float strait = 1.0-smoothstep(500.0,4100.0,abs(p.x)+abs(p.y)*2.1);
	float turn = smoothstep(300.0,8000.0,p.x);
	return vec2(0.42+1.65*strait, -0.36+1.2*turn);
}

// The same world-space phase anchors the wake surface to the moving ocean.
vec3 swell(vec2 p, vec3 camera, float time) {
	vec2 phase = vec2(dot(p, vec2(0.072,0.019)), dot(p, vec2(0.037,-0.096)));
	phase -= time * vec2(0.87, 1.1);
	vec2 wave = vec2(0.43, 0.18);
	vec2 d = wave * cos(phase);
	float near = 1.0 - smoothstep(250.0, 840.0, length(p-camera.xz));
	return near * vec3(dot(d, vec2(0.072,0.037)), dot(sin(phase), wave), dot(d, vec2(0.019,-0.096)));
}
