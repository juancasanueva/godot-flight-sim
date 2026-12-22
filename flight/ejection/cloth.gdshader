shader_type spatial;
render_mode cull_disabled;
// Parachute. The mesh is modelled full; a packed or collapsing canopy is drawn together
// around its axis, crown first when it fills. Y is up from the pilot's chest.

uniform vec4 tint : source_color;
instance uniform float opening = 1.0;
instance uniform float clock = 0.0;

const float HEM = 6.3;
const float CROWN = 8.35;

void vertex() {
	float crown = smoothstep(HEM, CROWN, VERTEX.y);
	float width = mix(.045, 1.0, clamp(opening * 1.5 - .5 * (1.0 - crown), 0.0, 1.0));
	width *= 1.0 + .05 * sin(clock * 3.1) * opening;
	float loose = 1.0 - opening;
	float around = atan(VERTEX.z, VERTEX.x);
	// Lines stay tied at the risers.
	float reach = smoothstep(.9, 2.2, VERTEX.y);
	VERTEX.xz *= mix(1.0, width, reach);
	float cloth = smoothstep(HEM - 1.5, HEM, VERTEX.y);
	VERTEX.y += cloth * (.05 * sin(around * 14.0 + clock * 11.0) + loose * .35 * sin(around * 5.0 - clock * 23.0));
	VERTEX.xz += cloth * loose * .3 * vec2(sin(clock * 19.0 + VERTEX.y * 2.0), cos(clock * 16.0 + VERTEX.y * 1.6));
}

void fragment() {
	ALBEDO = tint.rgb;
	ROUGHNESS = .9;
	SPECULAR = .2;
	// Thin nylon glows with the sun behind it.
	BACKLIGHT = tint.rgb * .55;
}
