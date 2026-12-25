shader_type spatial;
render_mode unshaded, cull_disabled;
// Roof lights and lamps. Lamps come on one after the other.
uniform vec3 colour : source_color = vec3(1.0);
uniform float strength = 1.0;
uniform float started = 1.0; // 0 dark, 1 all rows burn.
uniform bool lamps = false;

varying vec3 place;

void vertex() {
	place = VERTEX;
}

void fragment() {
	float row = clamp((place.z + 21.6) / 45.0, 0.0, 1.0);
	float on = lamps ? smoothstep(row * 0.8, row * 0.8 + 0.2, started) : 1.0;
	float ribs = lamps ? 1.0 : 0.86 + 0.14 * sin(place.z * 42.0);
	ALBEDO = colour * strength * on * ribs;
}
