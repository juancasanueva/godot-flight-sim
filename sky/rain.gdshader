shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, fog_disabled;

uniform float intensity;
uniform float drift;
uniform float night;
uniform float storm;
uniform vec3 streak = vec3(-5.5,-21.0,1.5);
varying float strength;

void vertex() {
	// Keep the lattice in world space; expose ribbons along relative motion.
	vec3 fall = vec3(-5.5,-21.0,1.5);
	vec3 offset = mod(MODEL_MATRIX[3].xyz + drift*fall - CAMERA_POSITION_WORLD, 40.0) - 20.0;
	float distance = length(offset);
	vec3 side = normalize(cross(offset,streak));
	// Limit apparent length near the camera. Only a night thunderstorm
	// gets long streaks; ordinary rain stays fine even after sunset.
	float long_streaks = storm > 0.9 ? night : 0.0;
	float span = mix(min(0.75,distance*0.064),1.3,long_streaks);
	vec3 p = offset + streak*VERTEX.y*min(0.026,span/length(streak)) + side*VERTEX.x*0.026;
	POSITION = PROJECTION_MATRIX * vec4(mat3(VIEW_MATRIX)*p,1.0);
	strength = smoothstep(2.5,6.0,distance) * (1.0-smoothstep(14.0,20.0,distance));
	strength *= 1.0-smoothstep(1310.0,2140.0,CAMERA_POSITION_WORLD.y);
	strength *= mix(0.54,1.0,long_streaks);
}

void fragment() {
	vec2 edge = abs(UV*2.0-1.0);
	ALPHA = strength * intensity * (1.0-edge.x) * (1.0-edge.y*edge.y);
	ALBEDO = mix(vec3(0.72,0.81,0.94),vec3(0.16,0.23,0.35),night);
}
