#include "res://flight/cockpit/steady.gdshaderinc"
uniform vec3 sun_local;
varying vec3 point;

void vertex() {
	HOLD_STEADY
	point = VERTEX;
}

// The distant terrain's cascades cannot resolve a 36 mm canopy bow.
// Intersect the light ray with its tilted plane and test the elliptical rim.
float shadow(vec3 p) {
	if (dot(sun_local, sun_local) < 0.01) {
		return 0.0;
	}
	float along = sun_local.z + 0.226 * sun_local.y;
	float t = -(p.z + 0.475 + 0.226 * (p.y + 0.204)) / max(0.001, along);
	vec2 hit = p.xy + sun_local.xy * t;
	float r = length((hit + vec2(0.0, 0.204)) / vec2(0.575, 0.66));
	float bow = 1.0 - smoothstep(0.017, 0.053, abs(r - 1.0));
	bow *= step(0.0, along) * step(-0.204, hit.y) * step(0.02, t);
	// Side rail casts a broader band across the lower console during turns.
	float side = sign(sun_local.x);
	float dist = (0.577 - side * p.x) / max(0.001, abs(sun_local.x));
	vec2 rail = p.yz + sun_local.yz * dist;
	float band = 1.0 - smoothstep(0.012, 0.05, abs(rail.x + 0.202));
	band *= step(0.02, dist) * step(-0.647, rail.y) * step(rail.y, 0.36);
	return max(bow, band);
}
